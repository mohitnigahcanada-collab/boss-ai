# SPEC 2: Wire Vision Node into `director.py`

## Objective
Update the main LangGraph state machine in `/home/mohit/Desktop/director/director.py` to insert the new `vision_node` between `design_review` and `execute`.

## Requirements

1. **Import the Node:**
   Near the top of the node import block in `director.py`, add:
   ```python
   from vision_node import vision_node
   ```

2. **Add Node to Graph:**
   Find where `graph.add_node` calls are made. Add:
   ```python
   graph.add_node("vision", vision_node)
   ```

3. **Update Edges:**
   Find this exact block (around line 520):
   ```python
   graph.add_edge("risk", "design_review")
   graph.add_conditional_edges("design_review", _after_design_review, {"execute": "execute", "report": "report"})
   ```
   
   Replace it with:
   ```python
   graph.add_edge("risk", "design_review")
   graph.add_edge("design_review", "vision")
   
   # New routing function
   def _after_vision(state):
       # If confidence is low, block it. Otherwise execute.
       if state.get("chance_of_success", 100) < 80:
           return "report"
       return "execute"
       
   graph.add_conditional_edges("vision", _after_vision, {"execute": "execute", "report": "report"})
   ```

## Execution
Follow the **STRICT RULES** (`0_STRICT_RULES.md`). Read `director.py` carefully, find the exact edge-routing lines, and surgically insert the new routing logic. Do not break the rest of the graph. Test your changes by ensuring `director.py` still parses without syntax errors.
