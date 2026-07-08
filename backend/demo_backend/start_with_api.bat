@echo off
:: AI 做菜眼镜 - 带阿里云 API 启动脚本
if "%DASHSCOPE_API_KEY%"=="" (
  echo [错误] 请先在当前终端设置 DASHSCOPE_API_KEY，不能把真实 key 写进脚本。
  exit /b 1
)
echo [启动] DASHSCOPE_API_KEY 已从环境变量读取
echo [启动] 启动后端服务 http://0.0.0.0:8790
python server.py --host 0.0.0.0 --port 8790
