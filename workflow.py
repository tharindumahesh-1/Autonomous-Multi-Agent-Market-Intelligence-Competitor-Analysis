"""
LangGraph Workflow - The Orchestration Engine
Implements the Directed Acyclic Graph (DAG) that coordinates all agents
"""

from langgraph.graph import StateGraph, END
from typing import TypedDict, Dict, List, Optional, Annotated
from agents import StrategistAgent, FieldAgent, LibrarianAgent, ConsultantAgent
from vector_store import VectorStoreManager
from urllib.parse import urlparse
import time
import operator


# Define the state that flows through the graph
class ResearchState(TypedDict):
    """State object that is passed between nodes in the graph"""
    
    # Input
    industry_query: str
    
    # Strategist outputs
    research_plan: Optional[Dict]
    
    # Field Agent outputs
    search_results: Dict[str, List]
    competitor_urls: List[str]
    
    # Librarian outputs
    scraped_data: List[Dict]
    documents_for_indexing: List[Dict]
    
    # Vector Store
    vector_store_ready: bool
    
    # Consultant outputs
    final_report: Optional[Dict]
    
    # Metadata
    current_step: str
    errors: Annotated[List[str], operator.add]
    session_id: str
    start_time: float


class CompetiScoutWorkflow:
    """
    Main orchestration class that manages the multi-agent workflow.
    Uses LangGraph to create a state machine.
    """
    
    def __init__(self):
        # Initialize agents
        self.strategist = StrategistAgent()
        self.field_agent = FieldAgent()
        self.librarian = LibrarianAgent()
        self.consultant = ConsultantAgent()
        self.vector_store = VectorStoreManager()
        
        # Build the graph
        self.workflow = self._build_graph()
        
    def _build_graph(self) -> StateGraph:
        """
        Construct the LangGraph state machine
        
        Flow: Strategist → Field Agent → Librarian → Vector Store → Consultant
        """
        
        # Create graph
        graph = StateGraph(ResearchState)
        
        # Add nodes (each node is an agent function)
        graph.add_node("strategist", self._strategist_node)
        graph.add_node("field_agent", self._field_agent_node)
        graph.add_node("librarian", self._librarian_node)
        graph.add_node("vector_indexing", self._vector_indexing_node)
        graph.add_node("consultant", self._consultant_node)
        
        # Define edges (flow)
        graph.set_entry_point("strategist")
        
        graph.add_edge("strategist", "field_agent")
        graph.add_edge("field_agent", "librarian")
        graph.add_edge("librarian", "vector_indexing")
        graph.add_edge("vector_indexing", "consultant")
        graph.add_edge("consultant", END)
        
        # Compile the graph
        return graph.compile()
    
    def _strategist_node(self, state: ResearchState) -> ResearchState:
        """
        Node 1: Strategic Planning
        Creates the research plan
        """
        print("\n" + "="*60)
        print("STRATEGIST AGENT: Creating Research Plan")
        print("="*60)
        
        try:
            plan = self.strategist.create_plan(state["industry_query"])
            
            print(f"Plan created with {plan['total_steps']} steps")
            print(f"Industry: {plan.get('industry', 'N/A')}")
            
            return {
                **state,
                "research_plan": plan,
                "current_step": "strategist_complete"
            }
            
        except Exception as e:
            error_msg = f"Strategist failed: {str(e)}"
            print(f" {error_msg}")
            return {
                **state,
                "errors": [error_msg],
                "current_step": "strategist_failed"
            }
    
    def _field_agent_node(self, state: ResearchState) -> ResearchState:
        """
        Node 2: Web Research
        Executes searches based on the plan
        """
        print("\n" + "="*60)
        print("FIELD AGENT: Conducting Web Research")
        print("="*60)
        
        try:
            plan = state.get("research_plan")
            
            # If strategist failed, we can't proceed with proper research
            if not plan:
                error_msg = "Field Agent failed: No research plan available (Strategist likely failed)"
                print(f" {error_msg}")
                return {
                    **state,
                    "errors": state.get("errors", []) + [error_msg],
                    "search_results": {},
                    "current_step": "field_agent_failed"
                }
            
            all_search_results = {}
            
            # Execute searches for each step in the plan
            for step in plan.get("steps", [])[:3]:  # Limit to first 3 steps for speed
                queries = step.get("search_queries", [])
                
                print(f"\n Step {step['step_number']}: {step['action']}")
                
                for query in queries[:2]:  # Limit queries per step
                    print(f"   Searching: {query}")
                    results = self.field_agent.search(query)
                    all_search_results[query] = results
                    time.sleep(1)  # Rate limiting
            
            # For explicit product comparisons, scrape pages found by the exact
            # product searches instead of generic industry-company search results.
            query_lower = state["industry_query"].lower()
            is_comparison = any(term in query_lower for term in ("compare", "comparison", " vs ", " versus"))
            if is_comparison:
                competitor_urls = []
                seen_urls = set()
                ignored_hosts = ("youtube.com", "youtu.be", "facebook.com", "instagram.com", "x.com")
                for search_result in all_search_results.values():
                    for source in search_result.get("sources", []):
                        url = source.get("url", "")
                        host = urlparse(url).netloc.lower()
                        if (url.startswith(("http://", "https://")) and host
                                and not any(host.endswith(ignored) for ignored in ignored_hosts)
                                and url not in seen_urls):
                            competitor_urls.append(url)
                            seen_urls.add(url)
                            if len(competitor_urls) >= 8:
                                break
                    if len(competitor_urls) >= 8:
                        break
            else:
                print("\nIdentifying competitor websites...")
                industry = plan.get("industry", state["industry_query"])
                competitor_urls = self.field_agent.get_competitor_urls(industry, num_competitors=5)
            
            print(f" Found {len(competitor_urls)} competitor websites")
            
            return {
                **state,
                "search_results": all_search_results,
                "competitor_urls": competitor_urls,
                "current_step": "field_agent_complete"
            }
            
        except Exception as e:
            error_msg = f"Field Agent failed: {str(e)}"
            print(f" {error_msg}")
            return {
                **state,
                "errors": [error_msg],
                "current_step": "field_agent_failed"
            }
    
    def _librarian_node(self, state: ResearchState) -> ResearchState:
        """
        Node 3: Data Extraction
        Scrapes websites and prepares documents
        """
        print("\n" + "="*60)
        print(" LIBRARIAN AGENT: Extracting & Processing Data")
        print("="*60)
        
        try:
            urls_to_scrape = state["competitor_urls"][:5]  # Limit to 5 for speed
            
            # Scrape websites
            scraped_data = self.librarian.scrape_multiple_urls(urls_to_scrape)
            
            # Prepare documents for indexing
            documents = self.librarian.prepare_documents_for_indexing()
            
            stats = self.librarian.get_scraping_statistics()
            print(f" Scraped {stats['total_pages_scraped']} pages")
            print(f" Prepared {len(documents)} document chunks")
            
            return {
                **state,
                "scraped_data": scraped_data,
                "documents_for_indexing": documents,
                "current_step": "librarian_complete"
            }
            
        except Exception as e:
            error_msg = f"Librarian failed: {str(e)}"
            print(f" {error_msg}")
            return {
                **state,
                "errors": [error_msg],
                "current_step": "librarian_failed"
            }
    
    def _vector_indexing_node(self, state: ResearchState) -> ResearchState:
        """
        Node 4: Vector Database Creation
        Creates FAISS index from documents
        """
        print("\n" + "="*60)
        print(" VECTOR STORE: Building Knowledge Base")
        print("="*60)
        
        try:
            documents = state["documents_for_indexing"]
            
            if not documents:
                # If no scraped content, use search results
                print(" No scraped documents, using search results")
                documents = self._convert_search_results_to_documents(
                    state["search_results"]
                )
            
            # Create FAISS index
            success = self.vector_store.create_index(documents)
            
            if success:
                stats = self.vector_store.get_statistics()
                print(f" Vector store ready with {stats['total_vectors']} vectors")
                
                # Save index
                self.vector_store.save_index(state["session_id"])
            
            return {
                **state,
                "vector_store_ready": success,
                "current_step": "vector_indexing_complete"
            }
            
        except Exception as e:
            error_msg = f"Vector indexing failed: {str(e)}"
            print(f" {error_msg}")
            return {
                **state,
                "errors": [error_msg],
                "vector_store_ready": False,
                "current_step": "vector_indexing_failed"
            }
    
    def _consultant_node(self, state: ResearchState) -> ResearchState:
        """
        Node 5: Report Generation
        Creates the final SWOT analysis and report
        """
        print("\n" + "="*60)
        print(" CONSULTANT AGENT: Generating Strategic Report")
        print("="*60)
        
        try:
            # Check if we have sufficient data to generate a meaningful report
            has_search_results = bool(state.get("search_results"))
            has_scraped_data = bool(state.get("scraped_data"))
            has_research_plan = state.get("research_plan") is not None
            
            # If critical data is missing due to API failures, don't generate a useless report
            if not has_research_plan and not has_search_results and not has_scraped_data:
                error_msg = "Cannot generate report: No research data available due to API failures"
                print(f" {error_msg}")
                return {
                    **state,
                    "errors": state.get("errors", []) + [error_msg],
                    "final_report": None,
                    "current_step": "consultant_failed"
                }
            
            # Gather all research data
            research_summary = self._compile_research_summary(state)
            
            # Get relevant context from vector store
            query = f"competitive analysis {state['industry_query']}"
            vector_context = self.vector_store.get_relevant_context(query)
            
            # Format competitor info
            competitor_info = self._format_competitor_info(state)
            
            # Generate report
            report = self.consultant.generate_report(
                research_data=research_summary + "\n\n" + vector_context,
                competitor_info=competitor_info,
                original_query=state["industry_query"]
            )
            
            # Calculate execution time
            execution_time = time.time() - state["start_time"]
            report["execution_time"] = execution_time
            
            print(f" Report generated ({report['word_count']} words)")
            print(f" Total execution time: {execution_time:.1f} seconds")
            
            return {
                **state,
                "final_report": report,
                "current_step": "complete"
            }
            
        except Exception as e:
            error_msg = f"Consultant failed: {str(e)}"
            print(f" {error_msg}")
            return {
                **state,
                "errors": [error_msg],
                "current_step": "consultant_failed"
            }
    
    def _convert_search_results_to_documents(self, search_results: Dict) -> List[Dict]:
        """Convert search results to document format"""
        documents = []
        
        for query, results in search_results.items():
            for source in results.get("sources", [])[:3]:
                documents.append({
                    "text": source.get("content", ""),
                    "metadata": {
                        "source": source.get("url", ""),
                        "title": source.get("title", ""),
                        "query": query
                    }
                })
        
        return documents
    
    def _compile_research_summary(self, state: ResearchState) -> str:
        """Compile all research findings into a summary"""
        summary_parts = [
            f"# Research Summary for: {state['industry_query']}\n"
        ]
        
        # Add research plan if available
        if state.get("research_plan"):
            summary_parts.append(f"\n## Research Plan\n{state['research_plan']}\n")
        
        # Add search insights
        if state.get("search_results"):
            summary_parts.append("\n## Search Findings\n")
            for query, results in state["search_results"].items():
                answer = results.get("answer", "")
                if answer:
                    summary_parts.append(f"**Search answer for: {query}**\n{answer}\n")
                for source in results.get("sources", [])[:3]:
                    title = source.get("title", "Untitled source")
                    url = source.get("url", "")
                    content = source.get("content", "")
                    summary_parts.append(
                        f"Source: {title}\nURL: {url}\nEvidence excerpt: {content[:1200]}\n"
                    )
        
        # If no data available, indicate this
        if len(summary_parts) == 1:
            summary_parts.append("\n[No research data available - analysis limited]\n")
        
        return "\n".join(summary_parts)
    
    def _format_competitor_info(self, state: ResearchState) -> Dict:
        """Format competitor information from scraped data"""
        competitor_info = {}
        
        for data in state.get("scraped_data", []):
            url = data.get("url", "")
            title = data.get("title", "Unknown")
            
            # Extract domain name as competitor name
            domain = url.split("//")[-1].split("/")[0]
            competitor_name = domain.replace("www.", "").split(".")[0].title()
            
            competitor_info[competitor_name] = {
                "url": url,
                "title": title,
                "sources": [url]
            }
        
        return competitor_info
    
    def run(self, industry_query: str, session_id: Optional[str] = None) -> Dict:
        """
        Execute the complete workflow
        
        Args:
            industry_query: User's market research question
            session_id: Optional session identifier
            
        Returns:
            Final state dictionary with report
        """
        # Create initial state
        initial_state = ResearchState(
            industry_query=industry_query,
            research_plan=None,
            search_results={},
            competitor_urls=[],
            scraped_data=[],
            documents_for_indexing=[],
            vector_store_ready=False,
            final_report=None,
            current_step="initialized",
            errors=[],
            session_id=session_id or f"session_{int(time.time())}",
            start_time=time.time()
        )
        
        print("\n Starting CompetiScout Analysis...")
        print(f" Query: {industry_query}")
        print(f" Session: {initial_state['session_id']}\n")
        
        # Execute workflow
        final_state = self.workflow.invoke(initial_state)
        
        print("\n" + "="*60)
        print(" WORKFLOW COMPLETE")
        print("="*60)
        
        if final_state.get("errors"):
            print(f"+ Errors encountered: {len(final_state['errors'])}")
            for error in final_state["errors"]:
                print(f"   - {error}")
        
        return final_state
    
    def answer_followup_question(
        self, 
        question: str, 
        session_id: str,
        previous_report: str
    ) -> str:
        """
        Answer follow-up questions using the vector store
        
        Args:
            question: User's question
            session_id: Session ID to load the correct vector store
            previous_report: The main report content
            
        Returns:
            Answer string
        """
        # Load the session's vector store
        self.vector_store.load_index(session_id)
        
        # Get relevant context
        context = self.vector_store.get_relevant_context(question, max_chars=2000)
        
        # Answer question
        answer = self.consultant.answer_question(
            question=question,
            context=context,
            previous_report=previous_report
        )
        
        return answer
