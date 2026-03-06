# Домашнее задание к занятию 6 «Создание собственных модулей».  Шелухин Юрий.

## Подготовка к выполнению

1. Создайте пустой публичный репозиторий в своём любом проекте: `my_own_collection`.
2. Скачайте репозиторий Ansible: `git clone https://github.com/ansible/ansible.git` по любому, удобному вам пути.
3. Зайдите в директорию Ansible: `cd ansible`.
4. Создайте виртуальное окружение: `python3 -m venv venv`.
5. Активируйте виртуальное окружение: `. venv/bin/activate`. Дальнейшие действия производятся только в виртуальном окружении.
6. Установите зависимости `pip install -r requirements.txt`.
7. Запустите настройку окружения `. hacking/env-setup`.
8. Если все шаги прошли успешно — выйдите из виртуального окружения `deactivate`.

#
<img src = "img/0-8-1.png" width = 60%>


9. Ваше окружение настроено. Чтобы запустить его, нужно находиться в директории `ansible` и выполнить конструкцию `. venv/bin/activate && . hacking/env-setup`.

## Основная часть

Ваша цель — написать собственный module, который вы можете использовать в своей role через playbook. Всё это должно быть собрано в виде collection и отправлено в ваш репозиторий.

**Шаг 1.** В виртуальном окружении создайте новый `my_own_module.py` файл.

**Шаг 2.** Наполните его содержимым:

```python
#!/usr/bin/python

# Copyright: (c) 2018, Terry Jones <terry.jones@example.org>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

DOCUMENTATION = r'''
---
module: my_test

short_description: This is my test module

# If this is part of a collection, you need to use semantic versioning,
# i.e. the version is of the form "2.5.0" and not "2.4".
version_added: "1.0.0"

description: This is my longer description explaining my test module.

options:
    name:
        description: This is the message to send to the test module.
        required: true
        type: str
    new:
        description:
            - Control to demo if the result of this module is changed or not.
            - Parameter description can be a list as well.
        required: false
        type: bool
# Specify this value according to your collection
# in format of namespace.collection.doc_fragment_name
extends_documentation_fragment:
    - my_namespace.my_collection.my_doc_fragment_name

author:
    - Your Name (@yourGitHubHandle)
'''

EXAMPLES = r'''
# Pass in a message
- name: Test with a message
  my_namespace.my_collection.my_test:
    name: hello world

# pass in a message and have changed true
- name: Test with a message and changed output
  my_namespace.my_collection.my_test:
    name: hello world
    new: true

# fail the module
- name: Test failure of the module
  my_namespace.my_collection.my_test:
    name: fail me
'''

RETURN = r'''
# These are examples of possible return values, and in general should use other names for return values.
original_message:
    description: The original name param that was passed in.
    type: str
    returned: always
    sample: 'hello world'
message:
    description: The output message that the test module generates.
    type: str
    returned: always
    sample: 'goodbye'
'''

from ansible.module_utils.basic import AnsibleModule


def run_module():
    # define available arguments/parameters a user can pass to the module
    module_args = dict(
        name=dict(type='str', required=True),
        new=dict(type='bool', required=False, default=False)
    )

    # seed the result dict in the object
    # we primarily care about changed and state
    # changed is if this module effectively modified the target
    # state will include any data that you want your module to pass back
    # for consumption, for example, in a subsequent task
    result = dict(
        changed=False,
        original_message='',
        message=''
    )

    # the AnsibleModule object will be our abstraction working with Ansible
    # this includes instantiation, a couple of common attr would be the
    # args/params passed to the execution, as well as if the module
    # supports check mode
    module = AnsibleModule(
        argument_spec=module_args,
        supports_check_mode=True
    )

    # if the user is working with this module in only check mode we do not
    # want to make any changes to the environment, just return the current
    # state with no modifications
    if module.check_mode:
        module.exit_json(**result)

    # manipulate or modify the state as needed (this is going to be the
    # part where your module will do what it needs to do)
    result['original_message'] = module.params['name']
    result['message'] = 'goodbye'

    # use whatever logic you need to determine whether or not this module
    # made any modifications to your target
    if module.params['new']:
        result['changed'] = True

    # during the execution of the module, if there is an exception or a
    # conditional state that effectively causes a failure, run
    # AnsibleModule.fail_json() to pass in the message and the result
    if module.params['name'] == 'fail me':
        module.fail_json(msg='You requested this to fail', **result)

    # in the event of a successful module execution, you will want to
    # simple AnsibleModule.exit_json(), passing the key/value results
    module.exit_json(**result)


def main():
    run_module()


if __name__ == '__main__':
    main()
```
Или возьмите это наполнение [из статьи](https://docs.ansible.com/ansible/latest/dev_guide/developing_modules_general.html#creating-a-module).

**Шаг 3.** Заполните файл в соответствии с требованиями Ansible так, чтобы он выполнял основную задачу: module должен создавать текстовый файл на удалённом хосте по пути, определённом в параметре `path`, с содержимым, определённым в параметре `content`.

**Шаг 4.** Проверьте module на исполняемость локально.

#
```
export ANSIBLE_LIBRARY=.
ansible localhost -m my_own_module -a 'path=/tmp/test.txt content="Hello, world!"'
```

<img src = "img/1-4-1.png" width = 60%>
<img src = "img/1-4-2.png" width = 60%>


**Шаг 5.** Напишите single task playbook и используйте module в нём.

#
Сохраним playbook в директории с домашним заданием. Запустим команду:
`ansible-playbook -M . my_own_module.yaml`

<img src = "img/1-5-1.png" width = 60%>
<img src = "img/1-5-2.png" width = 60%>


**Шаг 6.** Проверьте через playbook на идемпотентность.

#
<img src = "img/1-6-1.png" width = 60%>

**Шаг 7.** Выйдите из виртуального окружения.

**Шаг 8.** Инициализируйте новую collection: `ansible-galaxy collection init my_own_namespace.yandex_cloud_elk`.

**Шаг 9.** В эту collection перенесите свой module в соответствующую директорию.

**Шаг 10.** Single task playbook преобразуйте в single task role и перенесите в collection. У role должны быть default всех параметров module.

**Шаг 11.** Создайте playbook для использования этой role.

#
Проверим исполняемость.

<img src = "img/1-11-1.png" width = 60%>

**Шаг 12.** Заполните всю документацию по collection, выложите в свой репозиторий, поставьте тег `1.0.0` на этот коммит.

**Шаг 13.** Создайте .tar.gz этой collection: `ansible-galaxy collection build` в корневой директории collection.

**Шаг 14.** Создайте ещё одну директорию любого наименования, перенесите туда single task playbook и архив c collection.

**Шаг 15.** Установите collection из локального архива: `ansible-galaxy collection install <archivename>.tar.gz`.

**Шаг 16.** Запустите playbook, убедитесь, что он работает.

**Шаг 17.** В ответ необходимо прислать ссылки на collection и tar.gz архив, а также скриншоты выполнения пунктов 4, 6, 15 и 16.

## Необязательная часть

1. Реализуйте свой модуль для создания хостов в Yandex Cloud.
2. Модуль может и должен иметь зависимость от `yc`, основной функционал: создание ВМ с нужным сайзингом на основе нужной ОС. Дополнительные модули по созданию кластеров ClickHouse, MySQL и прочего реализовывать не надо, достаточно простейшего создания ВМ.
3. Модуль может формировать динамическое inventory, но эта часть не является обязательной, достаточно, чтобы он делал хосты с указанной спецификацией в YAML.
4. Протестируйте модуль на идемпотентность, исполнимость. При успехе добавьте этот модуль в свою коллекцию.
5. Измените playbook так, чтобы он умел создавать инфраструктуру под inventory, а после устанавливал весь ваш стек Observability на нужные хосты и настраивал его.
6. В итоге ваша коллекция обязательно должна содержать: clickhouse-role (если есть своя), lighthouse-role, vector-role, два модуля: my_own_module и модуль управления Yandex Cloud хостами и playbook, который демонстрирует создание Observability стека.

---

### Как оформить решение задания

Выполненное домашнее задание пришлите в виде ссылки на .md-файл в вашем репозитории.

---


## Подготовка к выполнению

1. Установите molecule и его драйвера: `pip3 install "molecule molecule_docker molecule_podman`.

# 
Установим пакет. 
```
pipx install molecule
pipx inject molecule molecule-docker
pipx inject molecule molecule-podman
```

2. Выполните `docker pull aragast/netology:latest` —  это образ с podman, tox и несколькими пайтонами (3.7 и 3.9) внутри.
   

## Основная часть

Ваша цель — настроить тестирование ваших ролей. 
Задача — сделать сценарии тестирования для vector. 
Ожидаемый результат — все сценарии успешно проходят тестирование ролей.

### Molecule

1. Запустите  `molecule test -s ubuntu_xenial` (или с любым другим сценарием, не имеет значения) внутри корневой директории clickhouse-role, посмотрите на вывод команды. Данная команда может отработать с ошибками или не отработать вовсе, это нормально. Наша цель - посмотреть как другие в реальном мире используют молекулу И из чего может состоять сценарий тестирования.

#
Создадим сценарий.
`molecule init scenario`
Протестируем
`molecule test -s ubuntu_bionic`

<img src = "img/2-1-1.png" width = 60%>


2. Перейдите в каталог с ролью vector-role и создайте сценарий тестирования по умолчанию при помощи `molecule init scenario --driver-name docker`.

#
Создадим сценарий.
`molecule init scenario docker`

<img src = "img/2-2-1.png" width = 60%>

Отредактируем файл `molecule.yml`.


3. Добавьте несколько разных дистрибутивов (oraclelinux:8, ubuntu:latest) для инстансов и протестируйте роль, исправьте найденные ошибки, если они есть.

#
Добавим обозначенные дистрибутивы, протестируем. Подобрать версию python для теста роли с oraclelinux-8 не cмог.
Корректно удалось протестировать работу molecule с ubuntu-latest.
`molecule test`

<img src = "img/2-3-1.png" width = 60%>


4. Добавьте несколько assert в verify.yml-файл для  проверки работоспособности vector-role (проверка, что конфиг валидный, проверка успешности запуска и др.). 

#
В файле verify.yml использованы три модуля assert:
Assert Vector config exists – проверяет наличие файла /etc/vector/vector.yml.
Assert Vector configuration is valid – проверяет успешность валидации конфигурации (код возврата vector validate равен 0).
Assert Vector is running – проверяет, что процесс Vector запущен (код возврата pgrep -x vector равен 0).

<img src = "img/2-4-1.png" width = 60%>
<img src = "img/2-4-2.png" width = 60%>

5. Запустите тестирование роли повторно и проверьте, что оно прошло успешно.

#

<img src = "img/2-5-1.png" width = 60%>

6. Добавьте новый тег на коммит с рабочим сценарием в соответствии с семантическим версионированием.

[tag](https://github.com/YuryShelukhin/ansible-05/releases/tag/v1.1)

### Tox

1. Добавьте в директорию с vector-role файлы из [директории](./example).
2. Запустите `docker run --privileged=True -v <path_to_repo>:/opt/vector-role -w /opt/vector-role -it aragast/netology:latest /bin/bash`, где path_to_repo — путь до корня репозитория с vector-role на вашей файловой системе.

#
<img src = "img/3-2-1.png" width = 60%>

3. Внутри контейнера выполните команду `tox`, посмотрите на вывод.

#
<img src = "img/3-3-1.png" width = 60%>

Из вывода tox видно, что он последовательно создаёт виртуальные окружения с разными версиями Python и Ansible, и в каждом выполняет команду:

`molecule test -s compatibility --destroy always`  cd /opt/vector-role
.tox/py39-ansible219/bin/pip install --upgrade 'community.docker>=3.0.0'
tox

На команду выводится ошибка:
`CRITICAL 'molecule/compatibility/molecule.yml' glob failed`

что означает, что в моей роли отсутствует сценарий Molecule с именем compatibility.

Это происходит потому, в файле tox.ini (который находится в корне роли vector-role) определены несколько тестовых окружений (например, py37-ansible210, py39-ansible30 и т.д.), и для каждого из них задана команда запуска Molecule с параметром -s compatibility. 
Tox ожидает, что в директории molecule/ существует поддиректория compatibility/ с файлом molecule.yml, однако такого сценария нет.


5. Создайте облегчённый сценарий для molecule с драйвером molecule_podman. Проверьте его на исполнимость.

#

<img src = "img/3-5-1.png" width = 60%>

6. Пропишите правильную команду в `tox.ini`, чтобы запускался облегчённый сценарий.
8. Запустите команду `tox`. Убедитесь, что всё отработало успешно.

#
<img src = "img/3-6-1.png" width = 60%>

Проблема в том, что внутри контейнера aragast/netology:latest команда docker подменена на podman (эмуляция Docker CLI). При этом: molecule создаёт контейнеры через настоящий Docker Engine (сокет проброшен с хоста), но при попытке выполнить docker exec (через модули raw или command в prepare.yml) используется podman, который не видит контейнеры, созданные Docker’ом, и выдаёт ошибку no container with name "ubuntulatest" found. В результате этап prepare не может выполниться, а затем и converge падает с той же ошибкой. Tox не проходит ни в одном окружении. Кроме того, aragast не позволяет корректно отработать взаимодействие с необходимыми версиями Python и Ansible, поэтому выполнение некоторых этапов завершается ошибкой. 

В качестве решения необходимо установить настоящий Docker CLI внутри контейнера, удалив подмену podman, либо готовить новый контейнер взамен предложенногого в задании Aragast.

9. Добавьте новый тег на коммит с рабочим сценарием в соответствии с семантическим версионированием.


После выполнения у вас должно получится два сценария molecule и один tox.ini файл в репозитории. Не забудьте указать в ответе теги решений Tox и Molecule заданий. В качестве решения пришлите ссылку на  ваш репозиторий и скриншоты этапов выполнения задания. 

[tag](https://github.com/YuryShelukhin/ansible-05/releases/tag/v2.0)