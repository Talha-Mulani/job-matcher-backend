from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import asyncio

async def scrape_indeed_jobs(role: str, location: str, max_jobs: int = 10) -> List[Dict]:
    """
    Scrape jobs from Indeed using Playwright and BeautifulSoup
    
    Args:
        role: Job role/title to search (e.g., "Software Engineer")
        location: Location to search (e.g., "Remote", "New York")
        max_jobs: Maximum number of jobs to scrape (default: 10)
    
    Returns:
        List of job dictionaries with keys: id, title, company, location, salary, posted_date, url, description
    """
    jobs = []
    
    async with async_playwright() as p:
        # Launch browser
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        
        try:
            # Build Indeed search URL
            search_url = f"https://in.indeed.com/jobs?q={role}&l={location}"
            
            # Navigate to Indeed
            await page.goto(search_url, wait_until="domcontentloaded")
            await asyncio.sleep(2)  # Wait for dynamic content
            
            # Get page HTML
            html = await page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            # Find job cards (Indeed has multiple possible selectors)
            job_cards = soup.find_all('div', class_='job_seen_beacon') or \
                       soup.find_all('td', class_='resultContent')
            
            for idx, card in enumerate(job_cards[:max_jobs]):
                try:
                    # Extract job title
                    title_elem = card.find('h2', class_='jobTitle') or card.find('a', class_='jcs-JobTitle')
                    title = title_elem.get_text(strip=True) if title_elem else "N/A"
                    
                    # Extract job URL
                    job_link = card.find('a', class_='jcs-JobTitle') or card.find('a')
                    job_url = f"https://in.indeed.com{job_link['href']}" if job_link and 'href' in job_link.attrs else ""
                    
                    # Extract company name
                    company_elem = card.find('span', {'data-testid': 'company-name'}) or \
                                  card.find('span', class_='companyName')
                    company = company_elem.get_text(strip=True) if company_elem else "N/A"
                    
                    # Extract location
                    location_elem = card.find('div', {'data-testid': 'text-location'}) or \
                                   card.find('div', class_='companyLocation')
                    job_location = location_elem.get_text(strip=True) if location_elem else location
                    
                    # Extract salary (if available)
                    salary_elem = card.find('div', class_='salary-snippet') or \
                                 card.find('span', class_='salary-snippet-container')
                    salary = salary_elem.get_text(strip=True) if salary_elem else None
                    
                    # Extract posted date
                    date_elem = card.find('span', class_='date')
                    posted_date = date_elem.get_text(strip=True) if date_elem else None
                    
                    # Extract job description snippet
                    desc_elem = card.find('div', class_='job-snippet') or card.find('ul')
                    description = desc_elem.get_text(strip=True) if desc_elem else ""
                    
                    # If we have a job URL, try to get full description
                    if job_url and description == "":
                        full_desc = await get_job_full_description(page, job_url)
                        description = full_desc if full_desc else "No description available"
                    
                    job = {
                        "id": f"indeed_{idx}_{hash(job_url)}",
                        "title": title,
                        "company": company,
                        "location": job_location,
                        "salary": salary,
                        "posted_date": posted_date,
                        "url": job_url,
                        "description": description[:1000]  # Truncate to 1000 chars
                    }
                    
                    jobs.append(job)
                
                except Exception as e:
                    print(f"Error parsing job card: {e}")
                    continue
            
        except Exception as e:
            print(f"Error scraping Indeed: {e}")
        
        finally:
            await browser.close()
    
    return jobs

async def get_job_full_description(page, job_url: str) -> Optional[str]:
    """
    Navigate to job detail page and extract full description
    
    Args:
        page: Playwright page object
        job_url: URL of the job posting
    
    Returns:
        Full job description as string or None
    """
    try:
        await page.goto(job_url, wait_until="domcontentloaded", timeout=10000)
        await asyncio.sleep(1)
        
        html = await page.content()
        soup = BeautifulSoup(html, 'html.parser')
        
        # Try different selectors for job description
        desc_elem = soup.find('div', id='jobDescriptionText') or \
                   soup.find('div', class_='jobsearch-jobDescriptionText')
        
        if desc_elem:
            return desc_elem.get_text(strip=True)
        
        return None
    
    except Exception as e:
        print(f"Error fetching full description: {e}")
        return None

# Test function
async def main():
    """Test the scraper"""
    print("Testing Indeed scraper...")
    jobs = await scrape_indeed_jobs("Software Engineer", "Remote", max_jobs=5)
    print(f"\nFound {len(jobs)} jobs:")
    for job in jobs:
        print(f"\n{job['title']} at {job['company']}")
        print(f"Location: {job['location']}")
        print(f"Salary: {job['salary']}")
        print(f"URL: {job['url']}")
        print(f"Description: {job['description'][:100]}...")

if __name__ == "__main__":
    asyncio.run(main())
