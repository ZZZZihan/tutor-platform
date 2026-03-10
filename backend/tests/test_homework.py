from datetime import UTC, datetime, timedelta


def create_class(client, teacher_headers, invite_code="CLASS1001"):
    response = client.post(
        "/api/classes",
        json={
            "name": "Test Class",
            "description": "Test Description",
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
            "title": "Homework 1",
            "content": "Solve problems",
            "video_bvid": "BV1xx411c7mD",
            "deadline": deadline,
            "attachments": [
                {
                    "file_name": "worksheet.pdf",
                    "file_url": "/uploads/worksheet.pdf",
                    "file_type": "application/pdf",
                }
            ],
        },
        headers=teacher_headers,
    )
    assert response.status_code == 201
    return response.json()


def test_create_homework_success(client, teacher_headers, future_deadline):
    classroom = create_class(client, teacher_headers)

    response = client.post(
        f"/api/classes/{classroom['id']}/homework",
        json={
            "title": "Homework 1",
            "content": "Solve problems",
            "video_bvid": "BV1xx411c7mD",
            "deadline": future_deadline,
            "attachments": [],
        },
        headers=teacher_headers,
    )

    assert response.status_code == 201
    data = response.json()
    assert data["class_id"] == classroom["id"]
    assert data["title"] == "Homework 1"


def test_create_homework_forbidden_for_student(client, teacher_headers, student_headers, future_deadline):
    classroom = create_class(client, teacher_headers)

    response = client.post(
        f"/api/classes/{classroom['id']}/homework",
        json={
            "title": "Homework 1",
            "content": "Solve problems",
            "video_bvid": None,
            "deadline": future_deadline,
            "attachments": [],
        },
        headers=student_headers,
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Teacher role required"


def test_list_and_get_homework_detail_for_class_member(client, teacher_headers, student_headers, future_deadline):
    classroom = create_class(client, teacher_headers, invite_code="CLASS2001")
    join_response = client.post("/api/classes/join", json={"invite_code": "CLASS2001"}, headers=student_headers)
    assert join_response.status_code == 200
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)

    list_response = client.get(f"/api/classes/{classroom['id']}/homework", headers=student_headers)
    assert list_response.status_code == 200
    assert [item["id"] for item in list_response.json()] == [homework["id"]]

    detail_response = client.get(f"/api/homework/{homework['id']}", headers=student_headers)
    assert detail_response.status_code == 200
    assert detail_response.json()["title"] == "Homework 1"


def test_update_homework_success(client, teacher_headers, future_deadline):
    classroom = create_class(client, teacher_headers, invite_code="CLASS3001")
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)
    updated_deadline = (datetime.now(UTC) + timedelta(days=5)).isoformat()

    response = client.put(
        f"/api/homework/{homework['id']}",
        json={
            "title": "Homework 1 Updated",
            "content": "Solve more problems",
            "deadline": updated_deadline,
            "attachments": [],
        },
        headers=teacher_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Homework 1 Updated"
    assert data["content"] == "Solve more problems"


def test_delete_homework_success(client, teacher_headers, future_deadline):
    classroom = create_class(client, teacher_headers, invite_code="CLASS4001")
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)

    delete_response = client.delete(f"/api/homework/{homework['id']}", headers=teacher_headers)
    assert delete_response.status_code == 204

    detail_response = client.get(f"/api/homework/{homework['id']}", headers=teacher_headers)
    assert detail_response.status_code == 404


def test_get_homework_detail_returns_404(client, teacher_headers):
    create_class(client, teacher_headers, invite_code="CLASS5001")

    response = client.get("/api/homework/9999", headers=teacher_headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Homework not found"


def test_list_homework_returns_403_for_non_member(client, teacher_headers, outsider_headers, future_deadline):
    classroom = create_class(client, teacher_headers, invite_code="CLASS6001")
    create_homework(client, teacher_headers, classroom["id"], future_deadline)

    response = client.get(f"/api/classes/{classroom['id']}/homework", headers=outsider_headers)

    assert response.status_code == 403
    assert response.json()["detail"] == "Not allowed to access this class"


def test_get_homework_detail_returns_403_for_non_member(client, teacher_headers, outsider_headers, future_deadline):
    classroom = create_class(client, teacher_headers, invite_code="CLASS7001")
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)

    response = client.get(f"/api/homework/{homework['id']}", headers=outsider_headers)

    assert response.status_code == 403
    assert response.json()["detail"] == "Not allowed to access this class"


def test_create_homework_returns_404_for_invalid_class(client, teacher_headers, future_deadline):
    response = client.post(
        "/api/classes/9999/homework",
        json={
            "title": "Homework 404",
            "content": "Missing class",
            "video_bvid": None,
            "deadline": future_deadline,
            "attachments": [],
        },
        headers=teacher_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Class not found"


def test_homework_attachments_persist_on_create_and_update(client, teacher_headers, future_deadline):
    classroom = create_class(client, teacher_headers, invite_code="CLASS8001")
    homework = create_homework(client, teacher_headers, classroom["id"], future_deadline)

    detail_response = client.get(f"/api/homework/{homework['id']}", headers=teacher_headers)
    assert detail_response.status_code == 200
    detail_data = detail_response.json()
    assert detail_data["attachments"] == [
        {
            "id": detail_data["attachments"][0]["id"],
            "homework_id": homework["id"],
            "file_name": "worksheet.pdf",
            "file_url": "/uploads/worksheet.pdf",
            "file_type": "application/pdf",
        }
    ]

    update_response = client.put(
        f"/api/homework/{homework['id']}",
        json={
            "attachments": [
                {
                    "file_name": "guide.docx",
                    "file_url": "/uploads/guide.docx",
                    "file_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                }
            ]
        },
        headers=teacher_headers,
    )

    assert update_response.status_code == 200
    update_data = update_response.json()
    assert update_data["attachments"] == [
        {
            "id": update_data["attachments"][0]["id"],
            "homework_id": homework["id"],
            "file_name": "guide.docx",
            "file_url": "/uploads/guide.docx",
            "file_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        }
    ]
