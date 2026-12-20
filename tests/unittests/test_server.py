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


def _csw_config(tmpdir, allow_internal_requests=None):
    config = configparser.ConfigParser()
    config.read_dict({
        'server': {'url': 'http://localhost/csw'},
        'manager': {'transactions': 'true', 'allowed_ips': '127.0.0.1'},
        'repository': {
            'database': 'sqlite:///' + str(tmpdir.join('records.db')),
            'table': 'records',
        },
    })
    if allow_internal_requests is not None:
        config.set('server', 'allow_internal_requests',
                   allow_internal_requests)
    return config


def test_config_without_allow_internal_requests(tmpdir):
    csw = server.Csw(_csw_config(tmpdir), {'QUERY_STRING': ''})

    assert getattr(csw, 'response', None) is None


@pytest.mark.parametrize('version', ['2.0.2', '3.0.0'])
@pytest.mark.parametrize('configured, expected', [
    (None, False),
    ('false', False),
    ('true', True),
])
def test_harvest_honours_allow_internal_requests(tmpdir, monkeypatch,
                                                 version, configured,
                                                 expected):
    calls = []

    def fake_http_request(method, url, **kwargs):
        calls.append(kwargs)
        raise RuntimeError('stop after fetch')

    monkeypatch.setattr(server.util, 'http_request', fake_http_request)

    csw = server.Csw(_csw_config(tmpdir, configured), {'QUERY_STRING': ''},
                     version=version)
    csw._gen_manager()
    monkeypatch.setattr(csw, '_test_manager', lambda: None)
    csw.requesttype = 'GET'
    csw.kvp = {
        'resourcetype': 'http://www.isotc211.org/2005/gmi',
        'source': 'http://example.org/record.xml',
    }

    csw.iface.harvest()

    assert calls == [{'allow_internal_requests': expected}]
