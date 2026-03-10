def create_class(client, teacher_headers, invite_code="REM1001"):
    response = client.post(
        "/api/classes",
        json={
            "name": "Reminder Class",
            "description": "Reminder Description",
            "invite_code": invite_code,
        },
        headers=teacher_headers,
    )
    assert response.status_code == 201
    return response.json()


def create_homework(client, teacher_headers, class_id, deadline):
    response = client.post(
        f"/api/classes/{class_id}/homework",
        json={
            "title": "Reminder Homework",
            "content": "Review content",
            "video_bvid": None,
            "deadline": deadline,
            "attachments": [],
        },
        headers=teacher_headers,
    )
    assert response.status_code == 201
    return response.json()


def test_create_and_list_reminders_success(client, teacher_headers, student_headers, future_deadline):
    classroom = create_class(client, teacher_headers)
    client.post("/api/classes/join", json={"invite_code": "REM1001"}, headers=student_headers)
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)

    create_response = client.post(
        f"/api/homework/{homework['id']}/reminders",
        json={"remind_at": future_deadline},
        headers=student_headers,
    )

    assert create_response.status_code == 201
    reminder = create_response.json()
    assert reminder["homework_id"] == homework["id"]

    list_response = client.get("/api/reminders", headers=student_headers)
    assert list_response.status_code == 200
    assert [item["id"] for item in list_response.json()] == [reminder["id"]]


def test_create_reminder_returns_409_for_duplicate(client, teacher_headers, student_headers, future_deadline):
    classroom = create_class(client, teacher_headers, invite_code="REM2001")
    client.post("/api/classes/join", json={"invite_code": "REM2001"}, headers=student_headers)
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)

    first_response = client.post(
        f"/api/homework/{homework['id']}/reminders",
        json={"remind_at": future_deadline},
        headers=student_headers,
    )
    assert first_response.status_code == 201

    duplicate_response = client.post(
        f"/api/homework/{homework['id']}/reminders",
        json={"remind_at": future_deadline},
        headers=student_headers,
    )

    assert duplicate_response.status_code == 409
    assert duplicate_response.json()["detail"] == "Reminder already exists"


def test_delete_reminder_success(client, teacher_headers, student_headers, future_deadline):
    classroom = create_class(client, teacher_headers, invite_code="REM3001")
    client.post("/api/classes/join", json={"invite_code": "REM3001"}, headers=student_headers)
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)

    create_response = client.post(
        f"/api/homework/{homework['id']}/reminders",
        json={"remind_at": future_deadline},
        headers=student_headers,
    )
    reminder_id = create_response.json()["id"]

    delete_response = client.delete(f"/api/reminders/{reminder_id}", headers=student_headers)
    assert delete_response.status_code == 204

    list_response = client.get("/api/reminders", headers=student_headers)
    assert list_response.status_code == 200
    assert list_response.json() == []


def test_delete_reminder_forbidden_for_other_user(
    client,
    teacher_headers,
    student_headers,
    outsider_headers,
    future_deadline,
):
    classroom = create_class(client, teacher_headers, invite_code="REM4001")
    client.post("/api/classes/join", json={"invite_code": "REM4001"}, headers=student_headers)
    client.post("/api/classes/join", json={"invite_code": "REM4001"}, headers=outsider_headers)
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)

    create_response = client.post(
        f"/api/homework/{homework['id']}/reminders",
        json={"remind_at": future_deadline},
        headers=student_headers,
    )
    reminder_id = create_response.json()["id"]

    response = client.delete(f"/api/reminders/{reminder_id}", headers=outsider_headers)

    assert response.status_code == 403
    assert response.json()["detail"] == "Not allowed to access this reminder"
