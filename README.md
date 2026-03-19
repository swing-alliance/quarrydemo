1.下载Python 3.9及以上，只要在终端输入python --version输出版本为3.9+即可

2.在项目根目录下运行python -m venv venv,然后运行venv\Scripts\activate,最后安装依赖pip install -r requirements.txt

3.启动程序uvicorn main:app --reload,如果失败尝试多次运行

4.浏览器访问http://127.0.0.1:8000


//由于deepseek api仅支持文本输入推理，不支持视觉推理api，要让项目实际落地需要openai api或是本地部署视觉模型，在此仅以关键伪代码演示
