---
tags:
  - ai-agents
  - llm-risks
  - agent-evaluation
  - model-monitoring
creation_date: 2025-08-06
---

>[!warning] ADD HEADINGS + copy into separate file and add highlights/colour

# 1 Intro to MAS & MAS Risks
- why agents?
	- automate tasks, efficient + low cost, frees up SMEs to work on high value tasks, can collaborate to problem solve 
	- evolution from single agent (LLM) to multi-agent systems (MAS)
- what risks do agents introduce?
	- collection of safe agents != safe system of agents
	- MAS challenges traditional AI/ML governance paradigm
		- emergent behaviours + novel failure modes - group dynamics and dynamiscm key factor
		- amplify existing LLM risks - cognitive limits, communication errors + biases, collective blind spots
		- shifting control paradigm - increasing autonomy to agent networks, reduced human oversight
		- nascent + limited prescedent compared to traditional AI 
- 6 key failure modes
	- cascading errors = small errors propagate + reinforced across network
	- communication breakdowns = misinterpret, lose info, loop overly 
	- uniform fragility = same model family makes similar mistakes for similar inputs
	- groupthink = agents reinforce errors/pathways, rather than independently verify
	- mindblindness = agents fail to grasp what others know/want/intend, leads to poor coordination
	- goal conflict = individually rational actions clash, produce bad group outcomes
## 1.1 Defining agents
- what makes an agent
	- action execution - ability for read or write actions in an environment
	- environment perception - observe + give to LLM 
	- tools = access to tools, APIs etc for task execution
	- memory/planning = to manage context + task coordination
	- reasoning = to guide iterative plan-act-observe (ReAct)
- LLM workflows vs agentic systems
	- spectrum of agenticness - not binary 
	- LLM workflows also suffer from same problems e.g. cascading errors 
## 1.2 Defining MAS topologies
- multi agent setting factors
	- connection layout - how agents linked and share data 
	- goal distribution - how tasks + objectives spread across agents
	- communication style - when + how agents exchange info
	- agent roles - capabilities + tools available per agent
- common multi agent settings 
	- solo agent = single agent handles entire task
		- uses tools, instructions + interacts with environment on it's own
		- risks = poor decisions, tool misuse, misunderstand context, planning errors
	- principal + task agents = principal breaks big task into parts, assigns tasks to specialist agents
		- 1 point of control, tracks state and progress
			- delegates handling, coding, writing, querying to task agents
		- risks = coordinator bottleneck, bad task splits, wrong task agent routing (+ downstream impacts)
	- collaborative swarm = loose group of semi-autonomous agents work together, share ideas + build on each other's inputs
		- agents have different roles/personas, no single boss - all talk + collaborate multi-directionally, together decompose problems + integrate solutions
		- risks = ???
	- decentralised task force = network of persisting, role specific agents to handle their own domains + occasional check ins
		- agents stay stateful + focused on specific function, self manage and coordinate only when required
		- risks = domain goals clear but w/o tight oversight can get conflict in system-wide outcomes    

![[Screenshot 2025-08-02 at 5.28.48 pm.png | center | 500]]

# 2 Failure Modes in MAS
- key risk drivers to failure modes in MAS
	- system complexity - num. possible outcomes grows exponentially when multiple agents interact, no guarantee task success will generalise to group-wide success
	- limited perspective - each agent sees only part of overall state, makes decisions on incomplete info 
	- unreliable peer assessment - agents struggle to eval each others' competencies, leads to poor delegation + uncritical acceptance of flawed inputs
	- dynamical instability - continuous adaptation to peer changing behaviours can break previously working patterns
	- path dependence - early errors can lock system into cascading failure trajectories (hard to reverse)
## 2.1 Cascading errors
## 2.2 Communication breakdowns
## 2.3 Uniform fragility 
## 2.4 Groupthink
## 2.5 Mindblindness
## 2.6 Goal conflict

- cascading errors = small errors propagate + reinforced across network
- communication breakdowns = misinterpret, lose info, loop overly 
- uniform fragility = same model family makes similar mistakes for similar inputs
- groupthink = agents reinforce errors/pathways, rather than independently verify
- mindblindness = agents fail to grasp what others know/want/intend, leads to poor coordination
- goal conflict = individually rational actions clash, produce bad group outcomes
