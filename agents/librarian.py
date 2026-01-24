"""
Librarian Agent (Indexing Node)
Scrapes websites and builds a FAISS vector database
"""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import re
from config import Config
import time


class LibrarianAgent:
    """
    The Librarian extracts structured data from websites,
    cleans it, and prepares it for embedding into FAISS.
    """
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.scraped_data = []
    
    def scrape_url(self, url: str) -> Optional[Dict]:
        """
        Scrape and extract text content from a URL
        
        Args:
            url: The webpage URL to scrape
            
        Returns:
            Dictionary with extracted content and metadata
        """
        try:
            # Fetch webpage
            response = requests.get(
                url, 
                headers=self.headers, 
                timeout=Config.REQUEST_TIMEOUT
            )
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Extract text
            text = soup.get_text(separator=' ', strip=True)
            
            # Clean text
            text = self._clean_text(text)
            
            # Limit content length
            if len(text) > Config.MAX_CONTENT_LENGTH:
                text = text[:Config.MAX_CONTENT_LENGTH]
            
            # Extract tables (for pricing data)
            tables = self._extract_tables(soup)
            
            # Extract structured data
            structured_data = {
                "url": url,
                "title": soup.title.string if soup.title else url,
                "content": text,
                "tables": tables,
                "word_count": len(text.split()),
                "scraped_at": time.time()
            }
            
            self.scraped_data.append(structured_data)
            return structured_data
            
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Failed to scrape {url}: {str(e)}")
            return None
        except Exception as e:
            print(f"⚠️ Error processing {url}: {str(e)}")
            return None
    
    def scrape_multiple_urls(self, urls: List[str]) -> List[Dict]:
        """
        Scrape multiple URLs sequentially
        
        Args:
            urls: List of URLs to scrape
            
        Returns:
            List of scraped data dictionaries
        """
        results = []
        
        for url in urls:
            print(f"📄 Scraping: {url}")
            data = self.scrape_url(url)
            if data:
                results.append(data)
            time.sleep(1)  # Rate limiting
        
        return results
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize extracted text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,!?$€£¥%\-()]', '', text)
        return text.strip()
    
    def _extract_tables(self, soup: BeautifulSoup) -> List[Dict]:
        """
        Extract and structure HTML tables (useful for pricing data)
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of structured table data
        """
        tables = []
        
        for table in soup.find_all('table'):
            table_data = {
                "headers": [],
                "rows": []
            }
            
            # Extract headers
            headers = table.find_all('th')
            if headers:
                table_data["headers"] = [h.get_text(strip=True) for h in headers]
            
            # Extract rows
            for row in table.find_all('tr'):
                cells = row.find_all(['td', 'th'])
                if cells:
                    row_data = [cell.get_text(strip=True) for cell in cells]
                    table_data["rows"].append(row_data)
            
            if table_data["rows"]:
                tables.append(table_data)
        
        return tables
    
    def extract_pricing_data(self, scraped_content: Dict) -> List[Dict]:
        """
        Extract pricing information from scraped content
        
        Args:
            scraped_content: Scraped data dictionary
            
        Returns:
            List of pricing items found
        """
        pricing_items = []
        text = scraped_content.get("content", "")
        
        # Regex patterns for pricing
        price_patterns = [
            r'\$\d+(?:,\d{3})*(?:\.\d{2})?',  # $1,234.56
            r'€\d+(?:,\d{3})*(?:\.\d{2})?',   # €1,234.56
            r'£\d+(?:,\d{3})*(?:\.\d{2})?',   # £1,234.56
            r'\d+(?:,\d{3})*(?:\.\d{2})?\s*(?:USD|EUR|GBP)',  # 1234.56 USD
        ]
        
        for pattern in price_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                # Extract context around the price
                index = text.find(match)
                context_start = max(0, index - 50)
                context_end = min(len(text), index + len(match) + 50)
                context = text[context_start:context_end]
                
                pricing_items.append({
                    "price": match,
                    "context": context,
                    "source_url": scraped_content.get("url")
                })
        
        # Also check tables
        for table in scraped_content.get("tables", []):
            for row in table.get("rows", []):
                for cell in row:
                    for pattern in price_patterns:
                        if re.search(pattern, cell):
                            pricing_items.append({
                                "price": cell,
                                "context": " | ".join(row),
                                "source_url": scraped_content.get("url"),
                                "from_table": True
                            })
        
        return pricing_items
    
    def chunk_content(self, content: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """
        Split content into overlapping chunks for better embeddings
        
        Args:
            content: Text content to chunk
            chunk_size: Maximum characters per chunk
            overlap: Overlap between chunks
            
        Returns:
            List of text chunks
        """
        if len(content) <= chunk_size:
            return [content]
        
        chunks = []
        start = 0
        
        while start < len(content):
            end = start + chunk_size
            
            # Try to break at sentence boundary
            if end < len(content):
                # Look for sentence ending
                sentence_end = content.rfind('.', start, end)
                if sentence_end > start + chunk_size // 2:
                    end = sentence_end + 1
            
            chunk = content[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - overlap
        
        return chunks
    
    def prepare_documents_for_indexing(self) -> List[Dict]:
        """
        Prepare all scraped data for FAISS indexing
        
        Returns:
            List of document dictionaries ready for embedding
        """
        documents = []
        
        for data in self.scraped_data:
            # Chunk the content
            chunks = self.chunk_content(data["content"])
            
            for i, chunk in enumerate(chunks):
                documents.append({
                    "text": chunk,
                    "metadata": {
                        "source": data["url"],
                        "title": data["title"],
                        "chunk_id": i,
                        "total_chunks": len(chunks)
                    }
                })
        
        return documents
    
    def get_scraping_statistics(self) -> Dict:
        """Get statistics about scraping activities"""
        return {
            "total_pages_scraped": len(self.scraped_data),
            "total_words": sum(d.get("word_count", 0) for d in self.scraped_data),
            "sources": [d["url"] for d in self.scraped_data]
        }
