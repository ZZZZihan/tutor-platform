def create_class(client, teacher_headers, invite_code="SUB1001"):
    response = client.post(
        "/api/classes",
        json={
            "name": "Submission Class",
            "description": "Submission Description",
            "invite_code": invite_code,
        },
        headers=teacher_headers,
    )
    assert response.status_code == 201
    return response.json()


def join_class(client, student_headers, invite_code):
    response = client.post(
        "/api/classes/join",
        json={"invite_code": invite_code},
        headers=student_headers,
    )
    assert response.status_code == 200
    return response.json()


def create_homework(client, teacher_headers, class_id, deadline):
    response = client.post(
        f"/api/classes/{class_id}/homework",
        json={
            "title": "Submission Homework",
            "content": "Answer all questions",
            "video_bvid": None,
            "deadline": deadline,
            "attachments": [],
        },
        headers=teacher_headers,
    )
    assert response.status_code == 201
    return response.json()


def submit_homework(client, student_headers, homework_id, content="My answer"):
    response = client.post(
        f"/api/homework/{homework_id}/submit",
        json={
            "content": content,
            "attachments": [
                {
                    "file_name": "answer.txt",
                    "file_url": "/uploads/answer.txt",
                    "file_type": "text/plain",
                }
            ],
        },
        headers=student_headers,
    )
    assert response.status_code == 201
    return response.json()


def test_submit_homework_success(client, teacher_headers, student_headers, future_deadline):
    classroom = create_class(client, teacher_headers)
    join_class(client, student_headers, "SUB1001")
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)

    response = client.post(
        f"/api/homework/{homework['id']}/submit",
        json={"content": "My answer", "attachments": []},
        headers=student_headers,
    )

    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "pending"
    assert data["content"] == "My answer"


def test_submit_homework_rejects_teacher(client, teacher_headers, future_deadline):
    classroom = create_class(client, teacher_headers, invite_code="SUB2001")
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)

    response = client.post(
        f"/api/homework/{homework['id']}/submit",
        json={"content": "Teacher answer", "attachments": []},
        headers=teacher_headers,
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Student role required"


def test_submit_homework_after_deadline_returns_400(client, teacher_headers, student_headers, past_deadline):
    classroom = create_class(client, teacher_headers, invite_code="SUB3001")
    join_class(client, student_headers, "SUB3001")
    homework = create_homework(client, teacher_headers, classroom["id"], past_deadline)

    response = client.post(
        f"/api/homework/{homework['id']}/submit",
        json={"content": "Late answer", "attachments": []},
        headers=student_headers,
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Homework deadline has passed"


def test_list_submissions_and_correct_submission_success(client, teacher_headers, student_headers, future_deadline):
    classroom = create_class(client, teacher_headers, invite_code="SUB4001")
    join_class(client, student_headers, "SUB4001")
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)
    submission = submit_homework(client, student_headers, homework["id"])

    list_response = client.get(f"/api/homework/{homework['id']}/submissions", headers=teacher_headers)
    assert list_response.status_code == 200
    assert [item["id"] for item in list_response.json()] == [submission["id"]]

    correct_response = client.put(
        f"/api/submissions/{submission['id']}/correct",
        json={
            "status": "corrected",
            "score": 95,
            "correction": "Well done",
        },
        headers=teacher_headers,
    )

    assert correct_response.status_code == 200
    data = correct_response.json()
    assert data["status"] == "corrected"
    assert data["score"] == 95


def test_list_submissions_forbidden_for_student(client, teacher_headers, student_headers, future_deadline):
    classroom = create_class(client, teacher_headers, invite_code="SUB5001")
    join_class(client, student_headers, "SUB5001")
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)
    submit_homework(client, student_headers, homework["id"])

    response = client.get(f"/api/homework/{homework['id']}/submissions", headers=student_headers)

    assert response.status_code == 403
    assert response.json()["detail"] == "Teacher role required"


def test_revise_submission_success(client, teacher_headers, student_headers, future_deadline):
    classroom = create_class(client, teacher_headers, invite_code="SUB6001")
    join_class(client, student_headers, "SUB6001")
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)
    submission = submit_homework(client, student_headers, homework["id"])

    correct_response = client.put(
        f"/api/submissions/{submission['id']}/correct",
        json={"status": "corrected", "score": 80, "correction": "Fix section 2"},
        headers=teacher_headers,
    )
    assert correct_response.status_code == 200

    revise_response = client.post(
        f"/api/submissions/{submission['id']}/revise",
        json={"content": "Updated answer", "attachments": []},
        headers=student_headers,
    )

    assert revise_response.status_code == 200
    data = revise_response.json()
    assert data["status"] == "revised"
    assert data["score"] is None
    assert data["correction"] == ""


def test_submit_homework_returns_409_for_duplicate_submission(client, teacher_headers, student_headers, future_deadline):
    classroom = create_class(client, teacher_headers, invite_code="SUB7001")
    join_class(client, student_headers, "SUB7001")
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)

    first_submission_response = client.post(
        f"/api/homework/{homework['id']}/submit",
        json={"content": "First answer", "attachments": []},
        headers=student_headers,
    )
    assert first_submission_response.status_code == 201

    response = client.post(
        f"/api/homework/{homework['id']}/submit",
        json={"content": "Second answer", "attachments": []},
        headers=student_headers,
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Homework already submitted"


def test_correct_submission_returns_422_for_invalid_status(client, teacher_headers, student_headers, future_deadline):
    classroom = create_class(client, teacher_headers, invite_code="SUB8001")
    join_class(client, student_headers, "SUB8001")
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)
    submission = submit_homework(client, student_headers, homework["id"])

    response = client.put(
        f"/api/submissions/{submission['id']}/correct",
        json={
            "status": "revised",
            "score": 90,
            "correction": "Invalid status payload",
        },
        headers=teacher_headers,
    )

    assert response.status_code == 422


def test_correct_submission_returns_400_when_already_corrected(client, teacher_headers, student_headers, future_deadline):
    classroom = create_class(client, teacher_headers, invite_code="SUB9001")
    join_class(client, student_headers, "SUB9001")
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)
    submission = submit_homework(client, student_headers, homework["id"])

    first_correct_response = client.put(
        f"/api/submissions/{submission['id']}/correct",
        json={
            "status": "corrected",
            "score": 88,
            "correction": "First review",
        },
        headers=teacher_headers,
    )
    assert first_correct_response.status_code == 200

    response = client.put(
        f"/api/submissions/{submission['id']}/correct",
        json={
            "status": "corrected",
            "score": 90,
            "correction": "Second review",
        },
        headers=teacher_headers,
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Only pending or revised submissions can be corrected"


def test_revise_submission_returns_403_for_different_student(client, teacher_headers, student_headers, outsider_headers, future_deadline):
    classroom = create_class(client, teacher_headers, invite_code="SUB1002")
    join_class(client, student_headers, "SUB1002")
    join_class(client, outsider_headers, "SUB1002")
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)
    submission = submit_homework(client, student_headers, homework["id"])

    response = client.post(
        f"/api/submissions/{submission['id']}/revise",
        json={"content": "Other student's revision", "attachments": []},
        headers=outsider_headers,
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Students can only revise their own submissions"
