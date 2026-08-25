import openai
import os
import sys

client = openai.OpenAI(
    api_key="sk-6c2dc651bbbf41d1a305790dc20e2503",
    base_url="https://api.deepseek.com/v1",
)

def ask(question, file_path=None):
    content = ""
    if file_path and os.path.exists(file_path):
        with open(file_path, 'r') as f:
            content = f.read()
        prompt = f"文件内容：\n{content[:4000]}\n\n问题：{question}"
    else:
        prompt = question
    
    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=[
            {"role": "system", "content": "你是一个代码分析助手，请用中文回答。"},
            {"role": "user", "content": prompt}
        ],
        max_tokens=2000,
    )
    return response.choices[0].message.content

if __name__ == "__main__":
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
        print(ask(question))
    else:
        print("用法: python3 deepseek_helper.py '你的问题'")
