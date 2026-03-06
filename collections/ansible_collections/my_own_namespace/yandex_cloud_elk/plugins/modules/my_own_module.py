#!/usr/bin/python

# Copyright: (c) 2018, Terry Jones <terry.jones@example.org>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

DOCUMENTATION = r'''
---
module: my_test

short_description: Create a text file on the remote host

version_added: "1.0.0"

description:
    - This module creates a text file at the specified path with the provided content.
    - If the file already exists and its content matches the provided content, no changes are made.
    - If the file exists but the content differs, the file is overwritten with the new content.
    - The module supports check mode to predict whether changes would occur.

options:
    path:
        description:
            - The absolute or relative path to the file to create.
            - The parent directories must already exist; otherwise the module will fail.
        required: true
        type: str
    content:
        description:
            - The content to write into the file.
            - This is a string and will be written as-is (no automatic newline appended).
        required: true
        type: str

author:
    - @Shelukhinyu
'''

EXAMPLES = r'''
- name: Create a file with simple content
  my_namespace.my_collection.my_test:
    path: /tmp/hello.txt
    content: "Hello, world!"

- name: Overwrite an existing file with new content
  my_namespace.my_collection.my_test:
    path: /tmp/hello.txt
    content: "New content here"

- name: Check what would happen without actually writing
  my_namespace.my_collection.my_test:
    path: /tmp/hello.txt
    content: "Hello, world!"
  check_mode: yes
'''

RETURN = r'''
path:
    description: The final path of the file (as passed in).
    type: str
    returned: always
    sample: "/tmp/hello.txt"
content:
    description: The content that was written (as passed in).
    type: str
    returned: always
    sample: "Hello, world!"
changed:
    description: Indicates if the file was modified or would be modified.
    type: bool
    returned: always
'''

import os
import tempfile
from ansible.module_utils.basic import AnsibleModule


def run_module():
    # Define available arguments/parameters
    module_args = dict(
        path=dict(type='str', required=True),
        content=dict(type='str', required=True)
    )

    # Seed result dict
    result = dict(
        changed=False,
        path='',
        content=''
    )

    module = AnsibleModule(
        argument_spec=module_args,
        supports_check_mode=True
    )

    # Retrieve parameters
    path = module.params['path']
    content = module.params['content']

    # Store parameters in result for return
    result['path'] = path
    result['content'] = content

    # Check if file already exists
    file_exists = os.path.exists(path)

    # Determine if the file needs to be changed
    needs_change = False
    if not file_exists:
        needs_change = True
    else:
        try:
            with open(path, 'r', encoding='utf-8') as f:
                existing_content = f.read()
            if existing_content != content:
                needs_change = True
        except (IOError, OSError) as e:
            module.fail_json(msg="Failed to read existing file '%s': %s" % (path, str(e)), **result)

    # Set result['changed'] accordingly
    result['changed'] = needs_change

    # If check mode, exit early without making changes
    if module.check_mode:
        module.exit_json(**result)

    # If no changes needed, exit successfully
    if not needs_change:
        module.exit_json(**result)

    # Otherwise, write the file atomically
    try:
        # Create a temporary file in the same directory to ensure cross-device moves work
        dirname = os.path.dirname(path) or '.'
        # Use a temporary file (will be automatically deleted unless we move it)
        with tempfile.NamedTemporaryFile(dir=dirname, mode='w', encoding='utf-8', delete=False) as tmp_file:
            tmp_file.write(content)
            tmp_path = tmp_file.name

        # Atomically move the temporary file to the target path
        module.atomic_move(tmp_path, path)

    except Exception as e:
        # Clean up the temporary file if it still exists
        if 'tmp_path' in locals() and os.path.exists(tmp_path):
            os.unlink(tmp_path)
        module.fail_json(msg="Failed to write file '%s': %s" % (path, str(e)), **result)

    # Success
    module.exit_json(**result)


def main():
    run_module()


if __name__ == '__main__':
    main()