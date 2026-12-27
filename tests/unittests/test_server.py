# =================================================================
#
# Authors: Tom Kralidis <tomkralidis@gmail.com>
#
# Copyright (c) 2020 Tom Kralidis
#
# Permission is hereby granted, free of charge, to any person
# obtaining a copy of this software and associated documentation
# files (the "Software"), to deal in the Software without
# restriction, including without limitation the rights to use,
# copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the
# Software is furnished to do so, subject to the following
# conditions:
#
# The above copyright notice and this permission notice shall be
# included in all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
# EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES
# OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
# NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT
# HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
# WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
# FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR
# OTHER DEALINGS IN THE SOFTWARE.
#
# =================================================================
"""Unit tests for pycsw.server"""

import configparser
import os

import pytest

from pycsw import server

pytestmark = pytest.mark.unit


def test_config_env_vars():

    os.environ['PYCSW_SERVER_URL'] = 'http://localhost:8000'

    cfg = """
    [server]
    home=/home/pycsw
    url=${PYCSW_SERVER_URL}
    """

    parser = configparser.ConfigParser(interpolation=server.EnvInterpolation())
    parser.read_string(cfg)

    assert parser['server']['url'] == 'http://localhost:8000'


@pytest.mark.parametrize('filename',
                         ['mappings.py', 'mappings.cfg', 'mappings'])
def test_load_mappings_from_filepath(tmpdir, filename):
    mappings_path = tmpdir.join(filename)
    mappings_path.write(
        'from pycsw.core.config import StaticContext\n'
        'MD_CORE_MODEL = StaticContext().md_core_model\n'
        "MD_CORE_MODEL['mappings']['pycsw:Title'] = 'custom_title'\n"
    )

    config = configparser.ConfigParser()
    config.read_dict({
        'server': {
            'url': 'http://localhost/csw',
            'allow_internal_requests': 'false',
        },
        'repository': {
            'database': 'sqlite:///' + str(tmpdir.join('records.db')),
            'table': 'records',
            'mappings': str(mappings_path),
        },
    })

    csw = server.Csw(config, {'QUERY_STRING': ''})

    assert getattr(csw, 'response', None) is None
    assert csw.context.md_core_model['mappings']['pycsw:Title'] == \
        'custom_title'
