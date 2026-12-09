# (C) Copyright 2005-2026 Enthought, Inc., Austin, TX
# All rights reserved.
#
# This software is provided without warranty under the terms of the BSD
# license included in LICENSE.txt and may be redistributed only under
# the conditions described in the aforementioned license. The license
# is also available online at http://www.enthought.com/licenses/BSD.txt
#
# Thanks for using Enthought open source!

"""
Tests for the ReadOnly trait type.

"""
import unittest

from traits.api import (
    HasTraits,
    Int,
    Property,
    ReadOnly,
    TraitError,
    Undefined,
)


class ObjectWithReadOnlyText(HasTraits):
    """ A dummy object that set the readonly trait in __init__

    There exists such usage in TraitsUI.
    """

    text = ReadOnly()

    def __init__(self, text, **traits):
        self.text = text
        super(ObjectWithReadOnlyText, self).__init__(**traits)


class TestReadOnlyTrait(unittest.TestCase):
    """ Test ReadOnly TraitType. """

    def test_set_readonly_trait_in_init(self):

        obj = ObjectWithReadOnlyText(text="ABC")
        self.assertEqual(obj.text, "ABC")

        with self.assertRaises(TraitError):
            obj.text = "XYZ"

        self.assertEqual(obj.text, "ABC")

    def test_first_assignment_notifies_observers(self):
        class Owner(HasTraits):
            child = ReadOnly()

        owner = Owner()
        events = []
        owner.observe(events.append, "child")

        owner.child = Undefined
        self.assertEqual(events, [])
        owner.child = "initial"
        with self.assertRaises(TraitError):
            owner.child = "replacement"
        with self.assertRaises(TraitError):
            del owner.child

        self.assertEqual(len(events), 1)
        self.assertIs(events[0].old, Undefined)
        self.assertEqual(events[0].new, "initial")

    def test_property_observes_nested_readonly_trait(self):
        class Child(HasTraits):
            value = Int()

        class Owner(HasTraits):
            child = ReadOnly()
            squared = Property(observe="child.value")

            def _get_squared(self):
                return self.child.value ** 2

        owner = Owner(child=Child())
        events = []
        owner.observe(events.append, "squared")
        owner.child.value = 2
        owner.child.value = 3

        self.assertEqual([event.new for event in events], [4, 9])
