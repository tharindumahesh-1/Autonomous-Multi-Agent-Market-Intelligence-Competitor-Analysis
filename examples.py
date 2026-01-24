"""
Example usage of CompetiScout workflow
Demonstrates how to use the system programmatically
"""

from workflow import CompetiScoutWorkflow
from config import Config
import json


def example_basic_analysis():
    """Basic usage example"""
    
    print("="*70)
    print("EXAMPLE 1: Basic Competitive Analysis")
    print("="*70)
    
    # Initialize workflow
    workflow = CompetiScoutWorkflow()
    
    # Run analysis
    query = "AI-powered video editing software for content creators"
    final_state = workflow.run(query)
    
    # Access results
    if final_state.get("final_report"):
        report = final_state["final_report"]
        print("\n REPORT GENERATED")
        print(f"Word Count: {report['word_count']}")
        print(f"Execution Time: {report['execution_time']:.1f}s")
        
        # Print first 500 characters
        print("\n" + report["content"][:500] + "...")
    
    return final_state


def example_with_followup_questions():
    """Example with Q&A"""
    
    print("\n" + "="*70)
    print("EXAMPLE 2: Analysis with Follow-Up Questions")
    print("="*70)
    
    # Initialize workflow
    workflow = CompetiScoutWorkflow()
    
    # Run analysis
    query = "Project management tools for remote teams"
    final_state = workflow.run(query)
    
    if not final_state.get("final_report"):
        print(" No report generated")
        return
    
    report_content = final_state["final_report"]["content"]
    session_id = final_state["session_id"]
    
    # Ask follow-up questions
    questions = [
        "What is the average pricing for these tools?",
        "Which competitor has the best mobile app?",
        "What features are customers requesting?"
    ]
    
    print("\nFOLLOW-UP QUESTIONS:\n")
    
    for i, question in enumerate(questions, 1):
        print(f"Q{i}: {question}")
        
        answer = workflow.answer_followup_question(
            question=question,
            session_id=session_id,
            previous_report=report_content
        )
        
        print(f"A{i}: {answer}\n")


def example_export_data():
    """Example of exporting data"""
    
    print("\n" + "="*70)
    print("EXAMPLE 3: Exporting Analysis Data")
    print("="*70)
    
    # Initialize workflow
    workflow = CompetiScoutWorkflow()
    
    # Run analysis
    query = "Customer support chatbot solutions"
    final_state = workflow.run(query)
    
    # Export to JSON
    export_data = {
        "query": final_state["industry_query"],
        "research_plan": final_state.get("research_plan"),
        "report": final_state["final_report"]["content"],
        "metadata": {
            "session_id": final_state["session_id"],
            "execution_time": final_state["final_report"]["execution_time"],
            "sources": [d["url"] for d in final_state.get("scraped_data", [])]
        }
    }
    
    # Save to file
    output_file = Config.REPORTS_DIR / f"report_{final_state['session_id']}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(export_data, f, indent=2)
    
    print(f"Report saved to: {output_file}")
    
    # Save markdown version
    md_file = Config.REPORTS_DIR / f"report_{final_state['session_id']}.md"
    with open(md_file, 'w', encoding='utf-8') as f:
        f.write(final_state["final_report"]["content"])
    
    print(f" Markdown saved to: {md_file}")


def example_custom_workflow():
    """Example of accessing individual agents"""
    
    print("\n" + "="*70)
    print("EXAMPLE 4: Using Individual Agents")
    print("="*70)
    
    from agents import StrategistAgent, FieldAgent
    
    # Use Strategist independently
    strategist = StrategistAgent()
    plan = strategist.create_plan("CRM software for real estate agents")
    
    print(" RESEARCH PLAN:")
    print(f"Industry: {plan.get('industry')}")
    print(f"Steps: {plan.get('total_steps')}")
    
    for step in plan.get("steps", []):
        print(f"\nStep {step['step_number']}: {step['action']}")
        print(f"Queries: {', '.join(step['search_queries'][:2])}")
    
    # Use Field Agent independently
    field_agent = FieldAgent()
    results = field_agent.search("Top CRM software 2025")
    
    print(f"\n SEARCH RESULTS:")
    print(f"Query: {results['query']}")
    print(f"Answer: {results['answer'][:200]}...")
    print(f"Sources: {len(results['sources'])}")


def main():
    """Run all examples"""
    
    try:
        # Validate configuration
        Config.validate()
        
        print("\n CompetiScout - Usage Examples\n")
        
        # Run examples (comment out if you want to run selectively)
        
        # Example 1: Basic analysis
        example_basic_analysis()
        
        # Example 2: With Q&A (uncomment to run)
        # example_with_followup_questions()
        
        # Example 3: Export data (uncomment to run)
        # example_export_data()
        
        # Example 4: Individual agents (uncomment to run)
        # example_custom_workflow()
        
        print("\n Examples completed successfully!")
        
    except ValueError as e:
        print(f" Configuration Error: {e}")
        print("Please set up your .env file with API keys")
    except Exception as e:
        print(f" Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
