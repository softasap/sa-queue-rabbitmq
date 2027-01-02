sa-queue-rabbitmq
=================

[![Build Status](https://github.com/softasap/sa-queue-rabbitmq/workflows/CI/badge.svg?event=push)](https://github.com/softasap/sa-queue-rabbitmq/actions?query=workflow%3ACI)

RabbitMQ is a messaging broker - an intermediary for messaging. It gives your applications a common platform to send and receive messages, and your messages a safe place to live until received

Role installs the RabbitMQ broker from the distro repositories (family-aware), starts and enables the service, renders `/etc/rabbitmq/rabbitmq.conf`, and optionally manages plugins, vhosts and users.

Supported families
------------------

| Family | Package | Service | Config |
|---|---|---|---|
| Debian/Ubuntu (apt) | `rabbitmq-server` | `rabbitmq-server` (systemd) | `/etc/rabbitmq/rabbitmq.conf` |

EL9 and Alpine are deliberately **not** covered: rabbitmq is not packaged in EL9 AppStream/BaseOS/EPEL 9 (dnf repodata verified 2026-12-28 — only the `librabbitmq` client library matches) nor in Alpine community (apk search verified 2026-12-28 on 3.18/3.19/3.20 — only `rabbitmq-c` client libs). Sourcing upstream `.deb`/`.rpm` builds would reintroduce the pinned-download design this migration removed, so those platforms are skipped rather than half-supported.

Version policy
--------------

Since 1.3.0 the broker install is **distro-tracked** on every family: versions differ between apt/dnf/apk by design (rabbitmq is packaged on all four families, but the distros freeze different releases). The legacy behavior — a GitHub-downloaded `.deb` pinned via `rabbitmq_version: 3.7.9` plus a `dl.bintray.com` erlang repository (bintray is dead) — was dropped during the boilerplate migration. The `rabbitmq_version` variable is retained for interface compatibility and now carries the **minimum broker version** the test suite asserts (default `3.8`).

Example of usage (all parameters are optional)

Simple
```
  roles:
    - {
        role: "sa-queue-rabbitmq"
      }
```

Advanced:

`rabbitmq_properties` is a list of `key = value` lines rendered into `/etc/rabbitmq/rabbitmq.conf` (modern cuttlefish config format). Historically the role templated the old erlang-term `rabbitmq.config` and patched it with `{regexp, line}` pairs — that format and the regexp-patching interface are gone with RabbitMQ's own config deprecation; express the same settings as cuttlefish keys instead.

```
  roles:
    - {
        role: "sa-queue-rabbitmq",
        rabbitmq_version: "3.8",
        rabbitmq_properties:
          - "vm_memory_high_watermark.relative = 0.6"
          - "disk_free_limit.absolute = 2GB",
        rabbitmq_plugins:
          - rabbitmq_management
          - rabbitmq_shovel,
        rabbitmq_user_remove:
          - guest,
        rabbitmq_vhosts:
          - myapp,
        rabbitmq_users:
          - user: app
            password: secret
            vhost: myapp
            configure_priv: ".*"
            read_priv: ".*"
            write_priv: ".*"
            tags: administrator
      }
```

Management plugin
-----------------

The `rabbitmq_management` plugin is enabled by default (override `rabbitmq_plugins`). It exposes the HTTP API + UI on port 15672, which is what ops tooling (`rabbitmqadmin`, the web UI) drives, and what this role's molecule suite uses for its acceptance test: declare a queue, publish a message, consume it back and assert the payload — through the real broker.

Molecule testing
----------------

Default scenario: libvirt VMs (ubuntu2404, debian13). Docker scenario: ubuntu2404 + ubuntu2604 containers (CI suite; the safe cgroup-v2 systemd recipe from the boilerplate is used — no host cgroup binds).

```
make molecule-libvirt            # full libvirt cycle
make molecule-libvirt-converge   # converge only (iteration gate)
make molecule-docker             # docker scenario
```

First broker boot is slow (epmd + mnesia init, 30-60s+) — the role and the verify stage use bounded `wait_for`/retry readiness checks, never sleeps.

Collections
-----------

The role uses the `community.rabbitmq` collection (rabbitmq_user/rabbitmq_vhost/rabbitmq_plugin modules):

```
ansible-galaxy collection install community.rabbitmq
```

Copyright and license
---------------------

Code is dual licensed under the [BSD 3 clause] (https://opensource.org/licenses/BSD-3-Clause) and the [MIT License] (http://opensource.org/licenses/MIT). Choose the one that suits you best.

Subscribe for roles updates at [FB] (https://www.facebook.com/SoftAsap/)
