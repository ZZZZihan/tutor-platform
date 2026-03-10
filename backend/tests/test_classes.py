def test_create_class_success(client, teacher_headers):
    response = client.post(
        "/api/classes",
        json={
            "name": "Math Class",
            "description": "Algebra basics",
            "invite_code": "MATH1001",
        },
        headers=teacher_headers,
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Math Class"
    assert data["invite_code"] == "MATH1001"
    assert data["members"][0]["role"] == "owner"


def test_create_class_forbidden_for_student(client, student_headers):
    response = client.post(
        "/api/classes",
        json={
            "name": "Math Class",
            "description": "Algebra basics",
            "invite_code": "MATH1001",
        },
        headers=student_headers,
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Teacher role required"


def test_list_classes_and_get_detail_after_join(client, teacher_headers, student_headers):
    create_response = client.post(
        "/api/classes",
        json={
            "name": "Physics",
            "description": "Mechanics",
            "invite_code": "PHY1001",
        },
        headers=teacher_headers,
    )
    assert create_response.status_code == 201
    class_id = create_response.json()["id"]

    join_response = client.post(
        "/api/classes/join",
        json={"invite_code": "PHY1001"},
        headers=student_headers,
    )

    assert join_response.status_code == 200
    assert join_response.json()["id"] == class_id

    list_response = client.get("/api/classes", headers=student_headers)
    assert list_response.status_code == 200
    assert [item["id"] for item in list_response.json()] == [class_id]

    detail_response = client.get(f"/api/classes/{class_id}", headers=student_headers)
    assert detail_response.status_code == 200
    assert detail_response.json()["name"] == "Physics"


def test_get_class_detail_returns_403_for_non_member(client, teacher_headers, outsider_headers):
    create_response = client.post(
        "/api/classes",
        json={
            "name": "Chemistry",
            "description": "Organic chemistry",
            "invite_code": "CHEM1001",
        },
        headers=teacher_headers,
    )
    assert create_response.status_code == 201
    class_id = create_response.json()["id"]

    response = client.get(f"/api/classes/{class_id}", headers=outsider_headers)

    assert response.status_code == 403
    assert response.json()["detail"] == "Not allowed to access this class"


def test_update_class_success(client, teacher_headers):
    create_response = client.post(
        "/api/classes",
        json={
            "name": "Biology",
            "description": "Cells",
            "invite_code": "BIO1001",
        },
        headers=teacher_headers,
    )
    assert create_response.status_code == 201
    class_id = create_response.json()["id"]

    response = client.put(
        f"/api/classes/{class_id}",
        json={
            "name": "Advanced Biology",
            "description": "Cell structures",
            "invite_code": "BIO2001",
        },
        headers=teacher_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Advanced Biology"
    assert data["invite_code"] == "BIO2001"


def test_delete_class_success(client, teacher_headers):
    create_response = client.post(
        "/api/classes",
        json={
            "name": "History",
            "description": "World history",
            "invite_code": "HIS1001",
        },
        headers=teacher_headers,
    )
    assert create_response.status_code == 201
    class_id = create_response.json()["id"]

    delete_response = client.delete(f"/api/classes/{class_id}", headers=teacher_headers)
    assert delete_response.status_code == 204

    detail_response = client.get(f"/api/classes/{class_id}", headers=teacher_headers)
    assert detail_response.status_code == 404


def test_join_class_returns_404_for_invalid_invite_code(client, student_headers):
    response = client.post(
        "/api/classes/join",
        json={"invite_code": "NOPE9999"},
        headers=student_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Invalid invite code"


def test_remove_member_success(client, teacher_headers, student_headers):
    create_response = client.post(
        "/api/classes",
        json={
            "name": "English",
            "description": "Writing",
            "invite_code": "ENG1001",
        },
        headers=teacher_headers,
    )
    assert create_response.status_code == 201
    class_id = create_response.json()["id"]

    join_response = client.post(
        "/api/classes/join",
        json={"invite_code": "ENG1001"},
        headers=student_headers,
    )
    assert join_response.status_code == 200
    student_id = next(member["user_id"] for member in join_response.json()["members"] if member["role"] == "member")

    remove_response = client.delete(
        f"/api/classes/{class_id}/members/{student_id}",
        headers=teacher_headers,
    )
    assert remove_response.status_code == 204

    members_response = client.get(f"/api/classes/{class_id}/members", headers=teacher_headers)
    assert members_response.status_code == 200
    assert len(members_response.json()) == 1


def test_remove_owner_returns_400(client, teacher_headers):
    create_response = client.post(
        "/api/classes",
        json={
            "name": "Geography",
            "description": "Maps",
            "invite_code": "GEO1001",
        },
        headers=teacher_headers,
    )
    assert create_response.status_code == 201
    classroom = create_response.json()
    class_id = classroom["id"]
    owner_id = classroom["members"][0]["user_id"]

    response = client.delete(
        f"/api/classes/{class_id}/members/{owner_id}",
        headers=teacher_headers,
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Cannot remove class owner"


def test_create_class_returns_409_for_duplicate_invite_code(client, teacher_headers):
    first_response = client.post(
        "/api/classes",
        json={
            "name": "First Class",
            "description": "First description",
            "invite_code": "DUPL1001",
        },
        headers=teacher_headers,
    )
    assert first_response.status_code == 201

    response = client.post(
        "/api/classes",
        json={
            "name": "Second Class",
            "description": "Second description",
            "invite_code": "DUPL1001",
        },
        headers=teacher_headers,
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Invite code already exists"


def test_join_class_twice_returns_existing_membership(client, teacher_headers, student_headers):
    create_response = client.post(
        "/api/classes",
        json={
            "name": "Repeat Join",
            "description": "Join twice",
            "invite_code": "JOIN1001",
        },
        headers=teacher_headers,
    )
    assert create_response.status_code == 201
    class_id = create_response.json()["id"]

    first_join_response = client.post(
        "/api/classes/join",
        json={"invite_code": "JOIN1001"},
        headers=student_headers,
    )
    assert first_join_response.status_code == 200
    first_join_data = first_join_response.json()
    student_id = next(member["user_id"] for member in first_join_data["members"] if member["role"] == "member")

    second_join_response = client.post(
        "/api/classes/join",
        json={"invite_code": "JOIN1001"},
        headers=student_headers,
    )

    assert second_join_response.status_code == 200
    second_join_data = second_join_response.json()
    assert second_join_data["id"] == class_id
    assert len([member for member in second_join_data["members"] if member["user_id"] == student_id]) == 1

    members_response = client.get(f"/api/classes/{class_id}/members", headers=teacher_headers)
    assert members_response.status_code == 200
    assert len(members_response.json()) == 2


def test_delete_class_returns_403_for_non_owner_manager(client, teacher_headers, student_headers, db_session):
    from app.models.classroom import ClassMember, ClassMemberRole

    create_response = client.post(
        "/api/classes",
        json={
            "name": "Owner Only",
            "description": "Delete restriction",
            "invite_code": "DEL1001",
        },
        headers=teacher_headers,
    )
    assert create_response.status_code == 201
    class_id = create_response.json()["id"]

    join_response = client.post(
        "/api/classes/join",
        json={"invite_code": "DEL1001"},
        headers=student_headers,
    )
    assert join_response.status_code == 200
    student_id = next(member["user_id"] for member in join_response.json()["members"] if member["role"] == "member")

    membership = db_session.query(ClassMember).filter_by(class_id=class_id, user_id=student_id).one()
    membership.role = ClassMemberRole.ADMIN
    db_session.add(membership)
    db_session.commit()

    response = client.delete(f"/api/classes/{class_id}", headers=student_headers)

    assert response.status_code == 403
    assert response.json()["detail"] == "Only class owner can delete the class"


def test_update_class_returns_403_for_non_manager_member(client, teacher_headers, student_headers):
    create_response = client.post(
        "/api/classes",
        json={
            "name": "Managed Class",
            "description": "Update restriction",
            "invite_code": "UPD1001",
        },
        headers=teacher_headers,
    )
    assert create_response.status_code == 201
    class_id = create_response.json()["id"]

    join_response = client.post(
        "/api/classes/join",
        json={"invite_code": "UPD1001"},
        headers=student_headers,
    )
    assert join_response.status_code == 200

    response = client.put(
        f"/api/classes/{class_id}",
        json={"name": "Unauthorized Update"},
        headers=student_headers,
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Not allowed to manage this class"


def test_remove_member_returns_403_for_non_manager_member(client, teacher_headers, student_headers, outsider_headers):
    create_response = client.post(
        "/api/classes",
        json={
            "name": "Member Removal",
            "description": "Removal restriction",
            "invite_code": "REM1001",
        },
        headers=teacher_headers,
    )
    assert create_response.status_code == 201
    class_id = create_response.json()["id"]

    student_join_response = client.post(
        "/api/classes/join",
        json={"invite_code": "REM1001"},
        headers=student_headers,
    )
    assert student_join_response.status_code == 200
    student_id = next(member["user_id"] for member in student_join_response.json()["members"] if member["role"] == "member")

    outsider_join_response = client.post(
        "/api/classes/join",
        json={"invite_code": "REM1001"},
        headers=outsider_headers,
    )
    assert outsider_join_response.status_code == 200
    owner_id = create_response.json()["members"][0]["user_id"]
    outsider_id = next(
        member["user_id"]
        for member in outsider_join_response.json()["members"]
        if member["user_id"] not in {owner_id, student_id}
    )

    response = client.delete(
        f"/api/classes/{class_id}/members/{outsider_id}",
        headers=student_headers,
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Not allowed to manage this class"
