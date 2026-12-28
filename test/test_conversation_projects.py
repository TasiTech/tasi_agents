from src.common.session_store import append_session_message
from test.test_agent_runtime import runtime
from test.test_api_security import login, server


def test_projects_create_group_move_and_preserve_conversations(server, runtime):
    client, _, _, _ = server
    alice, bob, admin = (login(client, user) for user in ("alice", "bob", "admin"))

    def project(name):
        response = client.post("/history/projects", headers=alice, json={"name": name})
        assert response.status_code == 200, response.text
        return response.json()["id"]

    first, second = project("Research"), project("Planning")
    assert client.post("/history/projects", headers=alice, json={"name": " research "}).status_code == 409
    assert client.post("/history/projects", headers=alice, json={"name": " "}).status_code == 422
    assert client.get("/history/projects", headers=bob).json()["projects"] == []
    assert client.put(f"/history/projects/{first}", headers=bob, json={"name": "Taken"}).status_code == 404
    assert client.put(f"/history/projects/{first}", headers=alice, json={"name": "Research notes"}).status_code == 200

    response = client.post("/history/project_session", headers=alice, json={"project_id": first})
    assert response.status_code == 200, response.text
    session = response.json()["session_id"]
    assert client.post("/history/project_session", headers=bob, json={"project_id": first}).status_code == 404

    def summaries(headers, project_id=None):
        params = {"project_id": project_id} if project_id else {}
        response = client.get("/history/session_summaries", headers=headers, params=params)
        assert response.status_code == 200, response.text
        return {row["id"]: row for row in response.json()["sessions"]}

    assert summaries(alice, first)[session]["recordCount"] == 0
    assert summaries(alice, second) == {}
    assert client.get("/history/session_summaries", headers=bob, params={"project_id": first}).status_code == 404
    assert client.get("/history/session_summaries", headers=admin,
                      params={"project_id": first, "user_id": "alice"}).status_code == 403

    append_session_message(user_id="alice", session_id=session, role="user", content="Project question")
    append_session_message(user_id="alice", session_id="other", role="user", content="Existing chat")
    assert summaries(alice, first)[session]["title"] == "Project question"
    assert summaries(alice)["other"]["project_id"] is None

    def move(session_id, project_id, headers=alice):
        return client.put("/history/session_project", headers=headers, json={
            "session_id": session_id, "project_id": project_id,
        })

    assert move("other", second).status_code == 200
    assert move(session, second, bob).status_code == 404
    assert move(session, second).status_code == 200
    assert set(summaries(alice, second)) == {session, "other"}
    assert summaries(alice, first) == {}
    assert client.get("/history/session_project", headers=bob, params={"session_id": session}).json()["project_id"] is None

    points = client.get("/history/branch_points", headers=alice, params={"session_id": session}).json()["points"]
    fork = client.post("/history/branch", headers=alice, json={"session_id": session, "message_id": points[-1]["id"]})
    assert fork.status_code == 200, fork.text
    assert summaries(alice, second)[fork.json()["session_id"]]["project_id"] == second
    assert move("other", None).status_code == 200
    assert client.delete(f"/history/projects/{second}", headers=alice).status_code == 200
    assert client.delete(f"/history/projects/{second}", headers=alice).status_code == 404
    assert summaries(alice)[session]["project_id"] is None
    assert summaries(alice)["other"]["title"] == "Existing chat"

    assert move(session, first).status_code == 200
    assert client.request("DELETE", "/history/delete", headers=alice,
                          json={"session_id": session, "keep_project": True}).status_code == 200
    assert summaries(alice, first)[session]["recordCount"] == 0
    assert client.request("DELETE", "/history/delete", headers=alice, json={"session_id": session}).status_code == 200
    assert session not in summaries(alice, first)


def test_conversation_can_choose_a_project_before_first_message(server, runtime):
    client, _, _, _ = server
    alice, bob = (login(client, user) for user in ("alice", "bob"))
    first = client.post("/history/projects", headers=alice, json={"name": "Research"}).json()["id"]
    second = client.post("/history/projects", headers=alice, json={"name": "Planning"}).json()["id"]
    session = "session_0f0ac0eb-164f-473c-8d6e-831e75d03b19"
    path = "/history/session_project"
    change = {"session_id": session, "project_id": first}

    assert client.put(path, headers=alice, json=change).status_code == 404
    assert client.put(path, headers=bob, json={**change, "allow_draft": True}).status_code == 404
    assert client.put(path, headers=alice, json={**change, "session_id": "live_internal", "allow_draft": True}).status_code == 404
    assert client.put(path, headers=alice, json={**change, "allow_draft": True}).json() == {"project_id": first}

    append_session_message(user_id="alice", session_id=session, role="user", content="Keep this message")
    assert client.put(path, headers=alice, json={**change, "project_id": second, "allow_draft": True}).json() == {"project_id": second}
    assert client.get(path, headers=alice, params={"session_id": session}).json() == {"project_id": second}
    assert client.put(path, headers=alice, json={**change, "project_id": None, "allow_draft": True}).json() == {"project_id": None}
    response = client.get("/history/records", headers=alice, params={"session_id": session})
    assert response.json()["records"][0]["text"] == "Keep this message"
