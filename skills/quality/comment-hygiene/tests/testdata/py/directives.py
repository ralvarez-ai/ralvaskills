#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""A docstring that spans
four lines in total
and should be reported
as a finding."""

# one
# two
# three
# four
x = 1  # noqa: E501 this inline directive is very long and must be ignored even though it exceeds one hundred characters

# a really long single line comment that goes past one hundred characters and should be reported as a line finding
