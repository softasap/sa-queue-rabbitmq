import os

import testinfra.utils.ansible_runner

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ["MOLECULE_INVENTORY_FILE"]).get_hosts("all")


def test_hosts_file(host):
    f = host.file("/etc/hosts")

    assert f.exists
    assert f.user == "root"
    assert f.group == "root"


def test_beanstalkd_installed(host):
    assert host.package("beanstalkd").is_installed


def test_beanstalkd_config(host):
    # family paths: debian/ubuntu /etc/default/beanstalkd, alpine
    # /etc/conf.d/beanstalkd
    dist = host.system_info.os
    if dist in ("ubuntu", "debian"):
        conf = host.file("/etc/default/beanstalkd")
    else:
        conf = host.file("/etc/conf.d/beanstalkd")
    assert conf.exists
