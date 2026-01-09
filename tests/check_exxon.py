from dotenv import load_dotenv
load_dotenv()

from src.agent_graph import build_agent

app = build_agent()
query = "ExxonMobil 1018 最近拿不到货，有什么替代品推荐？"
result = app.invoke({"input_query": query, "messages": []})
print(result['final_answer'])
