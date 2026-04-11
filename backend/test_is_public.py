#!/usr/bin/env python3
import sys
sys.path.insert(0, 'src')

from models.family_tree import FamilyTree, PrivacyLevel

# Create object without database session
tree = FamilyTree.__new__(FamilyTree)
tree.name = '测试'
tree.family_name = '张'

# Set privacy_level explicitly (without going through ORM)
# This is a workaround for testing
import sqlalchemy
tree.privacy_level = PrivacyLevel.PRIVATE
tree.allow_search = False

print(f'privacy_level: {tree.privacy_level}')
print(f'allow_search: {tree.allow_search}')
print(f'is_public(): {tree.is_public()}')
