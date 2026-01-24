"""
Field Agent (Researcher Node)
Uses Tavily API for high-precision web searches
"""

from tavily import TavilyClient
from typing import List, Dict
from config import Config
import time


class FieldAgent:
    """
    The Field Agent performs real-time web searches using Tavily AI.
    It focuses on finding recent, accurate data to avoid LLM hallucinations.
    """
    
    def __init__(self):
        self.client = TavilyClient(api_key=Config.TAVILY_API_KEY)
        self.search_history = []
    
    def search(self, query: str, search_depth: str = "advanced") -> List[Dict]:
        """
        Perform a web search using Tavily
        
        Args:
            query: The search query
            search_depth: "basic" or "advanced" (advanced searches more sources)
            
        Returns:
            List of search results with URLs, titles, and content
        """
        try:
            # Perform Tavily search
            response = self.client.search(
                query=query,
                search_depth=search_depth,
                max_results=Config.TAVILY_MAX_RESULTS,
                include_answer=True,  # Get AI-generated answer
                include_raw_content=False,  # Don't need full HTML
                include_images=False
            )
            
            # Extract and structure results
            results = {
                "query": query,
                "answer": response.get("answer", ""),
                "sources": []
            }
            
            for result in response.get("results", []):
                results["sources"].append({
                    "title": result.get("title", ""),
                    "url": result.get("url", ""),
                    "content": result.get("content", ""),
                    "score": result.get("score", 0.0)
                })
            
            # Track search
            self.search_history.append({
                "query": query,
                "timestamp": time.time(),
                "results_count": len(results["sources"])
            })
            
            return results
            
        except Exception as e:
            print(f"⚠️ Tavily search failed for '{query}': {str(e)}")
            return {
                "query": query,
                "answer": "",
                "sources": [],
                "error": str(e)
            }
    
    def multi_search(self, queries: List[str]) -> Dict[str, List[Dict]]:
        """
        Perform multiple searches sequentially
        
        Args:
            queries: List of search queries
            
        Returns:
            Dictionary mapping queries to their results
        """
        all_results = {}
        
        for query in queries:
            print(f"🔍 Searching: {query}")
            results = self.search(query)
            all_results[query] = results
            time.sleep(0.5)  # Rate limiting
        
        return all_results
    
    def get_competitor_urls(self, industry: str, num_competitors: int = 7) -> List[str]:
        """
        Find official websites of top competitors
        
        Args:
            industry: The industry/market to analyze
            num_competitors: Number of competitors to find
            
        Returns:
            List of competitor website URLs
        """
        query = f"top {num_competitors} {industry} companies official websites 2025"
        results = self.search(query, search_depth="advanced")
        
        # Extract unique domains
        urls = []
        seen_domains = set()
        
        for source in results.get("sources", []):
            url = source.get("url", "")
            if url:
                # Extract domain
                domain = url.split("//")[-1].split("/")[0]
                if domain not in seen_domains and len(urls) < num_competitors:
                    urls.append(url)
                    seen_domains.add(domain)
        
        return urls
    
    def search_competitor_pricing(self, competitor_name: str) -> Dict:
        """
        Specialized search for competitor pricing information
        
        Args:
            competitor_name: Name of the competitor
            
        Returns:
            Pricing information and sources
        """
        queries = [
            f"{competitor_name} pricing plans 2025",
            f"{competitor_name} cost pricing comparison",
            f"how much does {competitor_name} cost"
        ]
        
        all_data = {"competitor": competitor_name, "pricing_info": []}
        
        for query in queries:
            results = self.search(query, search_depth="advanced")
            if results.get("sources"):
                all_data["pricing_info"].append({
                    "query": query,
                    "answer": results.get("answer"),
                    "top_sources": results["sources"][:3]
                })
        
        return all_data
    
    def search_competitor_reviews(self, competitor_name: str) -> Dict:
        """
        Search for customer reviews and complaints
        
        Args:
            competitor_name: Name of the competitor
            
        Returns:
            Review data and sentiment
        """
        queries = [
            f"{competitor_name} customer reviews 2025",
            f"{competitor_name} complaints problems",
            f"{competitor_name} pros and cons"
        ]
        
        review_data = {"competitor": competitor_name, "reviews": []}
        
        for query in queries:
            results = self.search(query)
            if results.get("answer"):
                review_data["reviews"].append({
                    "query": query,
                    "summary": results["answer"],
                    "sources": [s["url"] for s in results.get("sources", [])[:2]]
                })
        
        return review_data
    
    def get_search_statistics(self) -> Dict:
        """Get statistics about searches performed"""
        return {
            "total_searches": len(self.search_history),
            "recent_queries": [s["query"] for s in self.search_history[-5:]]
        }
