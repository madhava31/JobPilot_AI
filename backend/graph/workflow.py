from langgraph.graph import END, StateGraph

from graph.nodes import career_mcp_node, github_mcp_node, job_mcp_node, resume_mcp_node
from graph.state import JobState


builder = StateGraph(JobState)

builder.add_node("resume_mcp", resume_mcp_node)
builder.add_node("github_mcp", github_mcp_node)
builder.add_node("job_mcp", job_mcp_node)
builder.add_node("career_mcp", career_mcp_node)

builder.set_entry_point("resume_mcp")

builder.add_edge("resume_mcp", "github_mcp")
builder.add_edge("github_mcp", "job_mcp")
builder.add_edge("job_mcp", "career_mcp")
builder.add_edge("career_mcp", END)

graph = builder.compile()
