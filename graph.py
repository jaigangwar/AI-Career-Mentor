from langgraph.graph import StateGraph, START, END
from state import AgentState
from agents import (
    resume_analyzer_node,
    jd_analyzer_node,
    career_intelligence_node,
    skill_gap_analyzer_node,
    ats_optimization_node,
    recommendation_node,
    learning_roadmap_node,
    project_recommendation_node,
    interview_prep_node,
    career_coach_node,
    report_generator_node
)

def route_target(state: AgentState):
    if state.get("target_type") == "JD":
        return "jd_analyzer"
    return "career_intelligence"

def build_graph():
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("resume_analyzer", resume_analyzer_node)
    workflow.add_node("jd_analyzer", jd_analyzer_node)
    workflow.add_node("career_intelligence", career_intelligence_node)
    workflow.add_node("skill_gap_analyzer", skill_gap_analyzer_node)
    workflow.add_node("ats_optimization", ats_optimization_node)
    workflow.add_node("recommendations", recommendation_node)
    workflow.add_node("learning_roadmap", learning_roadmap_node)
    workflow.add_node("project_recommendations", project_recommendation_node)
    workflow.add_node("interview_prep", interview_prep_node)
    workflow.add_node("career_coach", career_coach_node)
    workflow.add_node("report_generator", report_generator_node)

    # Define the edges
    workflow.add_edge(START, "resume_analyzer")
    
    # Conditional routing after resume analysis based on target type
    workflow.add_conditional_edges(
        "resume_analyzer",
        route_target,
        {
            "jd_analyzer": "jd_analyzer",
            "career_intelligence": "career_intelligence"
        }
    )

    # Re-converge at skill gap analyzer
    workflow.add_edge("jd_analyzer", "skill_gap_analyzer")
    workflow.add_edge("career_intelligence", "skill_gap_analyzer")
    
    # Sequential processing for the rest
    workflow.add_edge("skill_gap_analyzer", "ats_optimization")
    workflow.add_edge("ats_optimization", "recommendations")
    workflow.add_edge("recommendations", "learning_roadmap")
    workflow.add_edge("learning_roadmap", "project_recommendations")
    workflow.add_edge("project_recommendations", "interview_prep")
    workflow.add_edge("interview_prep", "career_coach")
    workflow.add_edge("career_coach", "report_generator")
    workflow.add_edge("report_generator", END)

    # Compile
    return workflow.compile()
