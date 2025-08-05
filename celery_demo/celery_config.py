from celery import Celery

# Celery 配置
celery = Celery(
    'tasks',
    broker='redis_cache://192.168.16.128:6379/0',
    backend='redis_cache://192.168.16.128:6379/0'
)

# 任务可靠性设置
celery.conf.task_acks_late = True  # 确保任务被正确处理后才确认
celery.conf.task_reject_on_worker_lost = True  # 防止任务丢失
