from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agent import agent

app = FastAPI()

app.add_middleware(
	CORSMiddleware,
	allow_origins=[
		"http://localhost:3000",
		"http://127.0.0.1:3000",
	],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

messages = []

@app.post('/respond')
async def respond(payload: dict):
	"""Generate a response using the agent.

	Accepts either {"messages": [...]} or {"query": "..."} and returns the agent's last message.
	"""
	if 'messages' in payload:
		req = {"messages": payload['messages']}
	elif 'query' in payload:
		req = {"messages": [{"role": "user", "content": payload['query']}]} 
	else:
		return {"error": "payload must contain 'messages' or 'query'"}

	response = agent.invoke(req)
	# response expected to have a 'messages' list; return last message content
	try:
		last = response['messages'][-1]
		return {"message": getattr(last, 'content', last.get('content') if isinstance(last, dict) else str(last))}
	except Exception as e:
		return {"error": str(e), "raw_response": response}
