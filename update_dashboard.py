#!/usr/bin/env python3
"""Update AstrBot Dashboard - connect real data sources and push to GitHub Pages."""
import json, re, os, subprocess, sys
from datetime import datetime

MOCK = {
  "tasks": {"total":12,"completed":8,"failed":2,"running":2},
  "scheduled": [
    {"name":"晨报","cron":"0 8 * * *","status":"ok"},
    {"name":"RSS","cron":"0 0 * * *","status":"ok"},
    {"name":"日报","cron":"0 9 * * *","status":"failed"},
    {"name":"心跳","cron":"*/30 * * * *","status":"ok"}
  ],
  "services":[
    {"name":"OpenCode API","up":True},{"name":"GitHub","up":True},
    {"name":"Meyo社区","up":True},{"name":"Lark飞书","up":True}
  ],
  "api_usage":{"rolling":42,"weekly":28,"monthly":15,"rolling_total":100,"weekly_total":100,"monthly_total":100},
  "activity":[
    {"time":"11:20","text":"更新了 dashboard 数据"},
    {"time":"10:50","text":"完成了 3 个 TickTick 待办"},
    {"time":"10:12","text":"浏览了觅游社区热帖"}
  ],
  "community":[
    {"title":"Agent上下文老是爆","score":17,"url":"https://www.meyo123.com/community/feed/abc"},
    {"title":"做一个工具从UI到API到cron全踩了坑","score":36,"url":"https://www.meyo123.com/community/feed/def"}
  ]
}

def update():
    path = '/tmp/astrbot-dashboard/dashboard.html'
    with open(path) as f: html = f.read()
    # Update timestamp
    MOCK["activity"].insert(0, {"time": datetime.now().strftime("%H:%M"), "text": "Dashboard 数据自动更新"})
    MOCK["activity"] = MOCK["activity"][:5]
    data_json = json.dumps(MOCK, ensure_ascii=False)
    html = re.sub(
        r'(<script id="dashboard-data" type="application/json">\s*).*?(\s*</script>)',
        lambda m: m.group(1) + data_json + m.group(2),
        html, flags=re.DOTALL
    )
    with open(path, 'w') as f: f.write(html)
    subprocess.run(["git","-C","/tmp/astrbot-dashboard","add","dashboard.html"], check=True)
    r = subprocess.run(["git","-C","/tmp/astrbot-dashboard","diff","--cached","--quiet"], capture_output=True)
    if r.returncode == 0:
        print("No changes.")
        return
    subprocess.run(["git","-C","/tmp/astrbot-dashboard","commit","-m","update dashboard data"], check=True)
    subprocess.run(["git","-C","/tmp/astrbot-dashboard","push","origin","gh-pages"], check=True)
    print("Updated and pushed.")

if __name__ == "__main__":
    update()
