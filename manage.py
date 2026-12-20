#!/usr/bin/env python
import os
import sys


def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'visiondesk.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError("Django is unavailable. Activate the project virtual environment.") from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
