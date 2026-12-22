import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
import sys

import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2") #384

load_dotenv()
my_api_key=os.getenv("GROQ_API_KEY")
if not my_api_key:
    raise ValueError("API key kaha hai bhai")
client=Groq(api_key=my_api_key)
groqmodel="openai/gpt-oss-120b"

##now we will create the knowledge base using embeddings and cosine similarity
documents = [
    "Employees receive 24 days of paid leave per year.",
   
    "Employees work from the office on Tuesday, Wednesday and Thursday. "
    "Monday and Friday are optional work-from-home days.",
   
    "Employees receive Rs 3000 per month for gym reimbursement.",
   
    "Employees can claim Rs 2000 per month for home internet.",
   
    "Employees have a 90 day notice period."
]
document_embeddings=model.encode(documents)

print(sys.getsizeof(document_embeddings))

##now we need to check the cosine similarity between the question and the documents to find the most relevant document
def cosine_similarity(a, b):
    return np.dot(a, b) / (
        np.linalg.norm(a) * np.linalg.norm(b)
    )


##this function will take the embedding of the question and return the most relevant document based on cosine similarity
def retrieve(qembedding):
    scores = []  # 0.4 
    for i, document in  enumerate(document_embeddings):
        score=cosine_similarity(qembedding,document )
        scores.append((score,documents[i]))##this will give score for each document and the document itself
    scores.sort(reverse=True)
    return scores[0]  #line#0.9

def ask_llm(question,context):
    sys_prompt=f"""answer in one line only. Answer only based on this context. do not hallucinate. Context: {context}"""
    system_message={
        "role": "system",
        "content": sys_prompt

    }
    message={
        "role": "user",
        "content": question
    }
    messages=[system_message, message]
    response=client.chat.completions.create(model=groqmodel, messages=messages)
    answer=response.choices[0].message.content
    return answer




query = "How much vacation do I get?"
##we also have to make the embedding of our query
qembedding=model.encode(query)
score,context=retrieve(qembedding)
answer=ask_llm(query,context)
print(answer)


##print(score)
##print(context)















##this complete block of code is a complete rag using cosine similarity but it is only for smaller 
##data because we didnt use vectorDB as it takes memory and time 