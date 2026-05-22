# Self-Build Queue

- [x] Create ~/Desktop/director/capabilities.py: a registry module that imports builderbrain_client and office_spawner, and exposes a health() function returning a dict of each capability's status.
- [x] Create ~/Desktop/director/report_writer.py: a module with summarize(log_path) that reads a log file and returns a short markdown summary of what happened.
- [x] Create ~/Desktop/director/smoke_tests.py: a script that runs a harmless task ('echo hello') through director.run and asserts a result came back.
- [x] Create ~/Desktop/director/lesson_analyzer.py: a module that reads boss-system/logs/selfbuild.log and prints how many tasks passed vs failed.
- [x] Create ~/Desktop/director/mission_packet.py: a module with make_packet(objective, tasks, done_criteria) that returns a formatted mission markdown string.
- [x] Create ~/Desktop/director/dashboard.py: a minimal Python http.server page on port 9000 showing contents of TASKS.md and selfbuild.log.
