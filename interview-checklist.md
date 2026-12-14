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

1.Module 1 - The arctitecture points us to the UI , its response and error handling , the gemini ai for communicating with the AI ,whenever a gemini api error occurs its displays "raise GeminiAPIError with a short message." The handler shows this as "AI call failed after 3 retries" to the user.
module 3a- The chat page sends messages to handler.py, which validates the employee and opens an MCP connection to call get_my_expense_claims. The tool reads asker_id so it only returns that employee's claims, then the model formats the answer.
module 3b - Added guard.py before the MCP connection - it uses regex to refuse requests about other employees before any AI call.
Module 6 - The chat page sends requests to the server, which calls the agent to answer questions or process receipts; the agent searches the handbook and checks expense rules, then Gemini generates the reply.

2.Module 2 - we get to know that our answer is right by clearing getting the rule id stated in the answer provided by the model .
Module 6 -I compare the rule ID in the answer against what the search found, and my eval cases catch when Gemini invents rules that don't exist.

3. Module 3a -  The agent can't access another employee's claims because the get_my_expense_claims tool takes no employee ID input - it reads asker_id from the request's _meta field that the desk controls, so the model can't forge it.
Module 3b -The agent can't process requests about other employees at all - guard.py scans for staff IDs with regex and refuses before opening MCP 
Module 4 -  The AI cannot decide claims—that's enforced by keeping decide_claim() pure Python with no AI calls inside.
Module 5 - The agent cannot  reuse approval links because each link carries a cryptographic signature that breaks if any character changes, and expired links are rejected based on timestamp comparison.

4. Module 1 - A runtime error of 503 should be displayed on the screen for the retry case and error 503 , 429 and network timeouts for any wifi failuer or ddos type of attack where from a single wifi connection many requestion are incoming .
5.Module 1 -only the synthetic and made up data should be allowed to be provided to the model also since the api keys are stores in the .env so those are never asked by the model .
Module 3a - The model gets the user's question, the available tool  and after it requests the tool, the claims data that came back. Keys stay in .env, and the asker's ID goes in _meta to the tool, not to the model


6.Module 2 -Vectors compared by similarity; the best k kept (top-k)  like this data structures finds the meaning rather than just finding out the exact words .
Module 3b - the model now sees multiple tools After each tool call in the loop, results go back to the model so it can decide if it needs another tool or has enough to answer.
Module 4 -  A set of (normalized_vendor, date) tuples built once from earlier claims makes each duplicate check a single lookup
Module 5 - HMAC-SHA256 for tamper-proof signatures because it proves the link came from the server and hasn't been altered, and constant-time comparison to prevent attackers from measuring how long signature checks take.

7. Module 1 - One answer costs about 75 - 82 tokens and it provides a answer in about 0.5 - 1 seconds based on the nework traffic and connectivity.roughly around 40 input tokens and 40 output tokens.
Module 2 - one answer cost about 791 tokens and it provides a answer in about 
1.8 to 2 seconds 
Module 3a -  one answer cost about 200 -400 tokens  total time is around 2 to 4 seconds .
Module 3b - 300 -500 tokens and takes 5 to 8 seconds .
Module 4 - IT runs in under a millisecond with zero tokens because it's pure Python no AI call. The full filing flow  costs one Gemini call, around 1,500 tokens in 6 seconds.
Module 6 -each answer uses about 1000-1500 input tokens and 50 - 200 output tokens

8.Module 1 - I developed call-gemini() in the module 1 which basically any question which we tend to ask in the chat interface of our syste "finnacle desk" it answers by calling the api call using the general api key provided by the gemini api keys .
Module 2 - Basically we first form chunks based on different rules that is 12 rules , then according to the rules the queries are then executed based on vector embeddings , cosine similarity .
Module 3a - I built the get_my_expense_claims MCP tool that reads an employee's claims from a data source and returns them as a list of dicts with claim_id, amount, date, status, and description.
module 3b - : I built guard.py regex check that refuses requests about other employees before any AI call and agent.py a LangGraph StateGraph with model step, tool step, and conditional routing that enforces the 4-call limit in code.
Module 4 - I built decide_claim() in claim_rules.py: three finance rules (meal limit, 30-day deadline, duplicates) in pure Python.
module 5 - I built signed approval links that let the manager decide claims by clicking Approve or Reject, where only the first click counts even if two arrive simultaneously .
Module 6 - I added two test cases to prove the system approves normal receipts automatically and catches malicious ones, 
