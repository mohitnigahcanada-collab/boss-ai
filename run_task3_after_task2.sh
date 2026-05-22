#!/bin/bash
TASK2_PID=$(cat /tmp/boss_task2_pid 2>/dev/null)
if [ -n "$TASK2_PID" ]; then
    echo "Waiting for Task 2 (PID $TASK2_PID) to finish..."
    while kill -0 $TASK2_PID 2>/dev/null; do
        sleep 15
        echo "$(date '+%H:%M:%S') Task 2 still running..."
    done
fi
echo "Task 2 done. Starting Task 3..."
source ~/.config/boss-system/load-keys.sh 2>/dev/null || true
echo "y" | /home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/boss.py \
  "Read /home/mohit/Desktop/director/TASK_3_SELF_IMPROVE.md and execute all 6 sections in order without stopping. Work only on /home/mohit/Desktop/boss-v2/ — never touch /home/mohit/Desktop/director/. Write TASK_3_DONE.md in the clone when complete." \
  2>&1 | tee /home/mohit/Desktop/director/boss-system/logs/task3.log
echo "Task 3 complete."
