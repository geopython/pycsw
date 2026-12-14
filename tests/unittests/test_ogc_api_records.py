import pytest
import json
from sqlalchemy import Column, Integer, String, create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker

from pycsw.ogc.api.records import API

pytestmark = pytest.mark.unit

Base = declarative_base()


class DummyRecord(Base):
    __tablename__ = "records"
    identifier = Column(String, primary_key=True)
    typename = Column(String)
    schema = Column(String)
    mdsource = Column(String)
    insert_date = Column(String)
    xml = Column(String)
    anytext = Column(String)
    language = Column(String)
    type = Column(String)
    title = Column(String)
    title_alternate = Column(String)
    abstract = Column(String)
    keywords = Column(String)
    keywordstype = Column(String)
    parentidentifier = Column(String)
    relation = Column(String)
    time_begin = Column(String)
    time_end = Column(String)
    topicategory = Column(String)
    resourcelanguage = Column(String)
    creator = Column(String)
    publisher = Column(String)
    contributor = Column(String)
    organization = Column(String)
    securityconstraints = Column(String)
    accessconstraints = Column(String)
    otherconstraints = Column(String)
    date = Column(String)
    date_revision = Column(String)
    date_creation = Column(String)
    date_publication = Column(String)
    date_modified = Column(String)
    format = Column(String)
    source = Column(String)
    crs = Column(String)
    geodescode = Column(String)
    denominator = Column(String)
    distancevalue = Column(String)
    distanceuom = Column(String)
    wkt_geometry = Column(String)
    servicetype = Column(String)
    servicetypeversion = Column(String)
    operation = Column(String)
    couplingtype = Column(String)
    operateson = Column(String)
    operatesonidentifier = Column(String)
    operatesoname = Column(String)
    degree = Column(String)
    classification = Column(String)
    conditionapplyingtoaccessanduse = Column(String)
    lineage = Column(String)
    responsiblepartyrole = Column(String)
    specificationtitle = Column(String)
    specificationdate = Column(String)
    specificationdatetype = Column(String)
    platform = Column(String)
    instrument = Column(String)
    sensortype = Column(String)
    cloudcover = Column(String)
    bands = Column(String)
    links = Column(String)
    contacts = Column(String)
    themes = Column(String)
    edition = Column(String)
    record_metadata = Column("metadata", String)
    metadata_type = Column(String)
    illuminationelevationangle = Column(Integer)


class DummyRepo:
    def __init__(self, session):
        self.session = session
        self.dataset = DummyRecord
        self.dbtype = "sqlite"
        self.stable_sort = True
        self.query_mappings = {
            "identifier": DummyRecord.identifier,
            "title": DummyRecord.title,
            "type": DummyRecord.type,
        }

    def query_collections(self, collection=None, limit=10):
        return []


def test_items_count_query_omits_order_by():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    session.add_all([
        DummyRecord(identifier="rec-2", title="Beta", type="dataset", links=""),
        DummyRecord(identifier="rec-1", title="Alpha", type="dataset", links=""),
    ])
    session.commit()

    api = API.__new__(API)
    api.config = {
        "server": {"url": "http://localhost:8000", "limit": 10, "pretty_print": False, "language": "en"},
        "repository": {"source": "sqlite:///:memory:"},
    }
    api.repository = DummyRepo(session)
    api.limit = 10
    api.stable_sort = True
    api.facets = []
    api.mode = "ogcapi-records"
    api.templates_path = None

    statements = []

    def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        statements.append(statement)

    event.listen(engine, "before_cursor_execute", before_cursor_execute)
    try:
        headers, status, content = api.items({}, None, {"f": "json", "sortby": "title"})
    finally:
        event.remove(engine, "before_cursor_execute", before_cursor_execute)

    assert status == 200
    body = json.loads(content)
    assert body["numberMatched"] == 2
    assert [f["id"] for f in body["features"]] == ["rec-1", "rec-2"]

    count_queries = [s for s in statements if "count(" in s.lower()]
    assert count_queries, f"Expected a count query, got: {statements}"
    for stmt in count_queries:
        assert "order by" not in stmt.lower(), f"Count query still has ORDER BY: {stmt}"

    select_queries = [
        s for s in statements
        if s.lower().lstrip().startswith("select") and "count(" not in s.lower()
    ]
    assert any("order by" in s.lower() for s in select_queries)
