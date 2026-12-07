# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.


1. Architecture: My project uses a FastAPI server and a chat interface, with handle() coordinating the request. Module 1 added Gemini integration, and Module 2 added handbook retrieval.

2. Answer correctness: I implemented handbook search in handbook_search.py, using vector similarity and top-k retrieval. The index contains 12 rules, and the test query about the meal limit returned FIN-001 with a similarity score of 0.72.

4. Model API failure: In gemini_client.py, I implemented a maximum of 3 attempts with exponential backoff. During testing, Gemini returned HTTP 429 twice before succeeding on the third attempt.

5. Data sent to the model: In gemini_client.py, I pass message_text as the model input and provide the system instruction separately. The API key is read from GEMINI_API_KEY in the environment.

6. Data structures and algorithms: Module 2 uses vector similarity search with top-k retrieval to find relevant handbook rules. It also uses a set of retrieved rule IDs to prevent the answer from citing rules that were not returned by the search.

7. Cost and latency: My Module 1 test returned 82 total tokens and took 5.64 seconds. Module 2's handbook search took 1.17 seconds in one logged request; I have not verified the monetary cost.

8. What I built: I implemented Gemini integration in Module 1 and handbook search in Module 2, including rule splitting, retrieval and rule-ID validation. My local Git tag module-1 marks the first module; I still need to verify the Module 2 commit and tag.


06/12/2026

Q1 answer: My project uses a FastAPI server and a chat interface to handle employee requests. The `handle()` function manages the request and connects it to the AI model and available tools. In Module 1, I added Gemini integration, and in Module 2, I added handbook search so the AI can answer questions using company rules. Each part has a separate responsibility, which makes the project easier to manage and maintain.

Q3 answer: In Module 3A, I built the `get_my_expense_claims` tool, which allows an employee to see only their own expense claims. The tool does not accept an employee ID as input from the AI model. Instead, it gets the employee's identity from the request metadata using `asker_id`. This prevents the model from requesting another employee's private claims. The tool also checks that the employee identity is available before returning any data.

Q5 answerr: In my project, I pass the user's message to Gemini along with a separate system instruction that guides its response. The Gemini API key is stored in the `.env` file and accessed through the `GEMINI_API_KEY` environment variable instead of being written directly in the code. Employee identity is taken from request metadata, not from the user's message, which helps prevent users from pretending to be someone else.

Q8 answer: I built FinnacleDesk step by step, module by module. I worked with Kiro using requirements, execution plans, code reviews, and testing checkpoints, and I documented the progress in the `guide-history` notes. For example, in Module 3A, I built the `get_my_expense_claims` tool, and I rejected Kiro's suggestion to sort claims by `submitted_on` because the requirement was to sort them by `expense_date`. I can show my Git tags and test results as evidence of the completed work.
 


 Module 3B
Q1. answer: 
In Module 3B, I added a privacy guard and a LangGraph-based agent to the existing application. `handler.py` first checks the request using `guard.py`. If the request is allowed, it passes it to `agent.py`, which handles AI responses and MCP tool calls.

Q2.answer: 
The guard checks whether the message contains an employee ID. It allows the request if no other employee's ID is mentioned. The agent then uses the available MCP tools to retrieve handbook information or expense claims and uses the results to prepare the response.

Q3.answer:
I implemented the privacy check in `guard.py` using a regular expression to identify employee IDs such as E012 or e017. It compares the detected ID with the authenticated user's ID. If they are different, the request is refused before reaching the AI or any tool.

Q4.answer:
Module 3B uses the existing `call_model()` helper, so the Gemini API handling remains unchanged. I also added a limit of four AI calls per request. If the fourth call still requests a tool instead of giving a final answer, the tool is not executed and a fallback response is used.

Q5.answer: 
The agent sends the conversation and available tool definitions to `call_model()`. The authenticated `asker_id` is kept separately in the agent state and passed during tool execution. This makes sure the employee identity comes from the authenticated request, not from the model's response.

Q6.answer:  
I used LangGraph's `StateGraph` with two main nodes: `model_step` and `tool_step`. The state stores the conversation, employee ID, AI call count, reply, execution steps, token usage and tool results. Conditional routing decides whether the agent should call a tool or finish the request.

Q7.answer:
I added token tracking to record input, output and total token usage across AI calls. The agent also records its execution steps and tool results. I have not yet verified the exact monetary cost or actual response latency, so I would use the recorded run data for those figures.

Q8.answer: 
I built Module 3B by adding `guard.py` for privacy checks and `agent.py` for managing the AI and MCP tool workflow. I used LangGraph to connect the model and tool steps, added a four-AI-call limit, and created an extra test in `tests/test_module3b_limit.py` to check that a tool is not executed after the fourth AI call. The main Module 3B tests passed 12 tests, and the additional call-limit test passed 1 test.

Module 4

Q3 answer:I built decide_claim() in claim_rules.py to ensure the AI does not make financial approval decisions. Python checks FIN-001 (meal limit), FIN-003 (30-day deadline), and FIN-008 (duplicate claims). If a claim is unclear or the employee's grade is unknown, it goes to manager review instead of automatic approval.
 

Q6 answer: In Module 4, I used a Python set of (vendor, date) pairs to detect duplicate expense claims. Vendor names are normalized before comparison, and set lookup makes duplicate checking efficient, approximately O(1) on average. The duplicate check also takes priority over the deadline check.

Q7 answer:In Module 4, decide_claim() uses plain Python code, so the three financial rule checks do not require additional AI calls or API tokens. The Module 4 test suite completed with 11 tests passed, and the full test suite passed 43 tests. The actual cost and response time should be measured from the AI calls in earlier modules, not assumed from these tests.


Q8 answer:In Module 4, I implemented decide_claim() in claim_rules.py to check meal limits, claim deadlines, and duplicate claims. I used Kiro to plan and implement the changes, reviewed the requirements and execution plan, and verified the result with 43 passing tests and 8/8 checks passing. I committed the work and pushed the module-4 Git tag to GitHub.


7/12/2026

Module 5 

Q3 answer:In Module 5, a claim cannot be approved or rejected through an invalid or tampered approval link. I implemented this in links.py using HMAC-SHA256 signatures and strict token validation. The manager's decision is recorded only if the claim is still in manager_review status, so a second click cannot change the first decision. All 9 Module 5 tests passed.

Q6 answer: In Module 5, I used a state-machine approach for the claim lifecycle and an atomic conditional SQL UPDATE in links.py. The UPDATE changes a claim only when its current status is manager_review, ensuring that the first manager decision wins. I also used HMAC-SHA256 and hmac.compare_digest() to verify approval-link signatures securely

Q8 answer: I built the manager approval system in `links.py`. I implemented secure approval links, token validation, and a check to ensure the first manager decision is final. I tested my work, and all 59 project tests passed. I used Kiro to guide development, maintained the project documentation, and saved my progress through Git commits.


Module 6:

Q2 answer: I used evaluations to check whether the AI gives accurate answers based on the company handbook. I also checked that the AI does not include rule IDs that were not returned by the search. 

Q7 answer:I checked the AI's response time, token usage and cost through the evaluation report. This helped me understand how much each response uses and how long it takes. 

Q8 answer:Across the modules, I gradually built FinnacleDesk by adding Gemini integration, handbook search, expense-claim tools, security checks, claim decisions and manager approvals. In Module 6, I worked on evaluating the system to check its performance and reliability. I used Kiro to help with development, tested my changes and tracked my progress using Git.

