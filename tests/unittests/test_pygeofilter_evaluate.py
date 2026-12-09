from pygeofilter.parsers.ecql import parse as parse_ecql
from sqlalchemy import Column, String
from sqlalchemy.orm import declarative_base
from sqlalchemy.sql.elements import BinaryExpression

from pycsw.core.pygeofilter_evaluate import to_filter

Base = declarative_base()


class DummyDataset(Base):
    __tablename__ = 'records'
    identifier = Column(String, primary_key=True)
    Resource_type = Column(String)


def test_to_filter_uppercase_field_mapping():
    ast = parse_ecql('resource_type = "foo"')
    mapping = {'Resource_type': DummyDataset.Resource_type}

    result = to_filter(ast, 'sqlite', mapping)
    assert isinstance(result, BinaryExpression)


def test_to_filter_unmapped_attribute_does_not_crash():
    ast = parse_ecql('unknown_field = "foo"')
    mapping = {'identifier': DummyDataset.identifier}

    result = to_filter(ast, 'sqlite', mapping)
    assert result is False
