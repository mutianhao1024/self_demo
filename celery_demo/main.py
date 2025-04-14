import uvicorn
from fastapi import FastAPI
from celery.result import AsyncResult
from celery_tasks import export_users_to_json

app = FastAPI()


# 触发 Celery 任务
@app.get("/export-users/")
async def trigger_export():
    task = export_users_to_json.delay()
    return {"task_id": task.id, "status": "Task started"}


# 获取任务状态
@app.get("/task-status/{task_id}")
async def get_task_status(task_id: str):
    task_result = AsyncResult(task_id)
    return {
        "task_id": task_id,
        "state": task_result.state,
        "result": task_result.result
    }


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
