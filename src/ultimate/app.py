from ultimate import history_messages

print(f"init history messages : {history_messages.get_history()}")
for i in range(10):
    if (i % 2 == 0):
        history_messages.add_message("user", f"Hello World{i}")
    else :
        history_messages.add_message("sys", f"Hello World{i}")

print(f" history messages : {history_messages.get_history()}")

recent_5 = history_messages.get_recent_messages(5)
print(f"current 5_history :  {recent_5}")

history_messages.clear_history()
print(f"clear history : {history_messages.get_history()}")
