from app import database


def test_tenant_cannot_read_another_tenants_documents_or_audit_events(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DATABASE_PATH", tmp_path / "docsure-test.db")
    database.initialize_database()

    northstar_document = database.create_document(
        tenant_id="northstar-health",
        filename="northstar-invoice.txt",
        raw_text="Invoice Number: INV-NORTH",
        uploaded_by="USR-100",
    )
    harbor_document = database.create_document(
        tenant_id="harbor-clinic",
        filename="harbor-invoice.txt",
        raw_text="Invoice Number: INV-HARBOR",
        uploaded_by="USR-200",
    )
    database.create_audit_event(
        tenant_id="northstar-health",
        actor_id="USR-100",
        event_type="document_uploaded",
        document_id=northstar_document["document_id"],
    )
    database.create_audit_event(
        tenant_id="harbor-clinic",
        actor_id="USR-200",
        event_type="document_uploaded",
        document_id=harbor_document["document_id"],
    )

    assert database.get_document(
        northstar_document["document_id"], "harbor-clinic"
    ) is None
    assert [item["document_id"] for item in database.list_documents("harbor-clinic")] == [
        harbor_document["document_id"]
    ]
    assert [event["tenant_id"] for event in database.list_audit_events("harbor-clinic")] == [
        "harbor-clinic"
    ]
