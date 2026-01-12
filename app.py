from flask import Flask, render_template, request, redirect, url_for
import os
from collections import Counter

app = Flask(__name__)

# ===== グローバル状態 =====
participants = {i: None for i in range(1, 6)}  # 1〜5
input_history = []
trial_count = 0
experiment_started = False
comparison_result = ""
comparison_info = ""
DISPLAY_MODE = "A"  # A: 数字表示, B: ID表示


# ===== 共通 =====
@app.route("/")
def join():
    return render_template("join.html")


@app.route("/select_id", methods=["POST"])
def select_id():
    pid = int(request.form["pid"])
    if pid == 6:
        return redirect(url_for("admin"))
    return redirect(url_for("participant", pid=pid))


# ===== 参加者 =====
@app.route("/participant/<int:pid>")
def participant(pid):
    return render_template(
        "participants.html",
        pid=pid,
        started=experiment_started,
        choice=participants[pid],
        trial_count=trial_count,
        result=comparison_result,
        history=input_history,
        info=comparison_info
    )


@app.route("/submit/<int:pid>", methods=["POST"])
def submit(pid):
    if experiment_started:
        value = int(request.form["value"])
        participants[pid] = value
        input_history.append(f"参加者{pid} → {value}")
    return redirect(url_for("participant", pid=pid))


# ===== 管理者 =====
@app.route("/admin")
def admin():
    return render_template(
        "admin.html",
        participants=participants,
        started=experiment_started,
        trial_count=trial_count,
        result=comparison_result,
        info=comparison_info,
        mode=DISPLAY_MODE
    )


@app.route("/start", methods=["POST"])
def start():
    global experiment_started, trial_count, participants, comparison_result, comparison_info
    experiment_started = True
    trial_count = 1
    comparison_result = ""
    comparison_info = ""
    participants = {i: None for i in range(1, 6)}
    return redirect(url_for("admin"))


@app.route("/compare", methods=["POST"])
def compare():
    global trial_count, comparison_result, comparison_info

    values = [v for v in participants.values() if v is not None]

    if len(values) < 5:
        comparison_result = "全員の入力が完了していません"
        return redirect(url_for("admin"))

    counter = Counter(values)
    duplicates = {k: v for k, v in counter.items() if v > 1}

    if not duplicates:
        comparison_result = "成功（全員不一致）"
        comparison_info = ""
    else:
        comparison_result = "失敗（被りあり）"
        trial_count += 1

        if DISPLAY_MODE == "A":
            comparison_info = f"被っている数字: {list(duplicates.keys())}"
        else:
            dup_ids = []
            for num in duplicates:
                dup_ids += [pid for pid, v in participants.items() if v == num]
            comparison_info = f"被っているID: {sorted(dup_ids)}"

    return redirect(url_for("admin"))


@app.route("/reset_inputs", methods=["POST"])
def reset_inputs():
    global participants, comparison_info
    participants = {i: None for i in range(1, 6)}
    comparison_info = ""
    return redirect(url_for("admin"))


@app.route("/toggle_mode", methods=["POST"])
def toggle_mode():
    global DISPLAY_MODE
    DISPLAY_MODE = "B" if DISPLAY_MODE == "A" else "A"
    return redirect(url_for("admin"))


# ===== 起動 =====
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
