from typing import TypedDict, Optional, Dict, Any, List

class AgentState(TypedDict):
    # Inputs
    resume_text: str
    target_type: str # "JD" or "Career Goal"
    job_description: Optional[str]
    career_goal: Optional[str]
    
    # Processed Data
    parsed_profile: Dict[str, Any]
    jd_analysis: Optional[Dict[str, Any]]
    career_intelligence: Optional[Dict[str, Any]]
    
    # Analysis & Scoring
    gap_analysis: Dict[str, Any]
    ats_score: Dict[str, Any]
    
    # Recommendations & Planning
    recommendations: Dict[str, Any]
    learning_roadmap: Dict[str, Any]
    project_recommendations: Dict[str, Any]
    interview_prep: Dict[str, Any]
    career_coach_plan: Dict[str, Any]
    
    # Final Output
    final_report: str
