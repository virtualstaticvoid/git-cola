"""Test the rebase module"""
from __future__ import absolute_import, division, print_function, unicode_literals

from cola import rebase


def test_RebaseInstructionParser_unabbrev():
    assert rebase.RebaseInstructionParser.unabbrev('p') == 'pick'
    assert rebase.RebaseInstructionParser.unabbrev('r') == 'reword'
    assert rebase.RebaseInstructionParser.unabbrev('e') == 'edit'
    assert rebase.RebaseInstructionParser.unabbrev('s') == 'squash'
    assert rebase.RebaseInstructionParser.unabbrev('f') == 'fixup'
    assert rebase.RebaseInstructionParser.unabbrev('x') == 'exec'
    assert rebase.RebaseInstructionParser.unabbrev('b') == 'break'
    assert rebase.RebaseInstructionParser.unabbrev('d') == 'drop'
    assert rebase.RebaseInstructionParser.unabbrev('l') == 'label'
    assert rebase.RebaseInstructionParser.unabbrev('t') == 'reset'
    assert rebase.RebaseInstructionParser.unabbrev('m') == 'merge'
    assert rebase.RebaseInstructionParser.unabbrev('u') == 'update-ref'


def test_RebaseInstructionParser_unabbrev_full():
    assert rebase.RebaseInstructionParser.unabbrev('pick') == 'pick'
    assert rebase.RebaseInstructionParser.unabbrev('reword') == 'reword'
    assert rebase.RebaseInstructionParser.unabbrev('edit') == 'edit'
    assert rebase.RebaseInstructionParser.unabbrev('squash') == 'squash'
    assert rebase.RebaseInstructionParser.unabbrev('fixup') == 'fixup'
    assert rebase.RebaseInstructionParser.unabbrev('exec') == 'exec'
    assert rebase.RebaseInstructionParser.unabbrev('break') == 'break'
    assert rebase.RebaseInstructionParser.unabbrev('drop') == 'drop'
    assert rebase.RebaseInstructionParser.unabbrev('label') == 'label'
    assert rebase.RebaseInstructionParser.unabbrev('reset') == 'reset'
    assert rebase.RebaseInstructionParser.unabbrev('merge') == 'merge'
    assert rebase.RebaseInstructionParser.unabbrev('update-ref') == 'update-ref'


def test_parse_with_empty_string():
    assert rebase.RebaseInstructionParser().parse('') == []


def test_parse_pick():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'pick 97e14c2 a comment\n'
            'p 97e14c2 a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.CommitInstruction)
        assert instruction.command() == "pick"
        assert instruction.enabled
        assert instruction.action == 'pick'
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message() == 'a comment'
        assert instruction.instruction() == 'pick 97e14c2 a comment'


def test_parse_pick_disabled():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# pick 97e14c2 a comment\n'
            '# p 97e14c2 a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.CommitInstruction)
        assert instruction.command() == "pick"
        assert not instruction.enabled
        assert instruction.action == 'pick'
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message() == 'a comment'
        assert instruction.instruction() == '# pick 97e14c2 a comment'


def test_parse_reword():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'reword 97e14c2 a comment\n'
            'r 97e14c2 a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.CommitInstruction)
        assert instruction.command() == "reword"
        assert instruction.enabled
        assert instruction.action == 'reword'
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message() == 'a comment'
        assert instruction.instruction() == 'reword 97e14c2 a comment'


def test_parse_reword_disabled():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# reword 97e14c2 a comment\n'
            '# r 97e14c2 a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.CommitInstruction)
        assert instruction.command() == "reword"
        assert not instruction.enabled
        assert instruction.action == 'reword'
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message() == 'a comment'
        assert instruction.instruction() == '# reword 97e14c2 a comment'


def test_parse_edit():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'edit 97e14c2 a comment\n'
            'e 97e14c2 a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.CommitInstruction)
        assert instruction.command() == "edit"
        assert instruction.enabled
        assert instruction.action == 'edit'
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message() == 'a comment'
        assert instruction.instruction() == 'edit 97e14c2 a comment'


def test_parse_edit_disabled():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# edit 97e14c2 a comment\n'
            '# e 97e14c2 a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.CommitInstruction)
        assert instruction.command() == "edit"
        assert not instruction.enabled
        assert instruction.action == 'edit'
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message() == 'a comment'
        assert instruction.instruction() == '# edit 97e14c2 a comment'


def test_parse_squash():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'squash 97e14c2 a comment\n'
            's 97e14c2 a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.CommitInstruction)
        assert instruction.command() == "squash"
        assert instruction.enabled
        assert instruction.action == 'squash'
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message() == 'a comment'
        assert instruction.instruction() == 'squash 97e14c2 a comment'


def test_parse_squash_disabled():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# squash 97e14c2 a comment\n'
            '# s 97e14c2 a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.CommitInstruction)
        assert instruction.command() == "squash"
        assert not instruction.enabled
        assert instruction.action == 'squash'
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message() == 'a comment'
        assert instruction.instruction() == '# squash 97e14c2 a comment'


def test_parse_drop():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'drop 97e14c2 a comment\n'
            'd 97e14c2 a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.CommitInstruction)
        assert instruction.command() == "drop"
        assert instruction.enabled
        assert instruction.action == 'drop'
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message() == 'a comment'
        assert instruction.instruction() == 'drop 97e14c2 a comment'


def test_parse_drop_disabled():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# drop 97e14c2 a comment\n'
            '# d 97e14c2 a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.CommitInstruction)
        assert instruction.command() == "drop"
        assert not instruction.enabled
        assert instruction.action == 'drop'
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message() == 'a comment'
        assert instruction.instruction() == '# drop 97e14c2 a comment'


def test_parse_fixup():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'fixup 97e14c2 fixup! a comment\n'
            'f 97e14c2 fixup! a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.FixupInstruction)
        assert instruction.command() == "fixup"
        assert instruction.enabled
        assert not instruction.use_commit_message
        assert not instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'fixup! a comment'
        assert instruction.message() == 'fixup! a comment'
        assert instruction.instruction() == 'fixup 97e14c2 fixup! a comment'


def test_parse_fixup_disabled():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# fixup 97e14c2 fixup! a comment\n'
            '# f 97e14c2 fixup! a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.FixupInstruction)
        assert instruction.command() == "fixup"
        assert not instruction.enabled
        assert not instruction.use_commit_message
        assert not instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'fixup! a comment'
        assert instruction.message() == 'fixup! a comment'
        assert instruction.instruction() == '# fixup 97e14c2 fixup! a comment'


def test_parse_fixup_use_commit_message():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'fixup -C 97e14c2 fixup! a comment\n'
            'f -C 97e14c2 fixup! a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.FixupInstruction)
        assert instruction.command() == "fixup"
        assert instruction.enabled
        assert instruction.use_commit_message
        assert not instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'fixup! a comment'
        assert instruction.message() == 'fixup! a comment'
        assert instruction.instruction() == 'fixup -C 97e14c2 fixup! a comment'


def test_parse_fixup_use_commit_message_disabled():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# fixup -C 97e14c2 fixup! a comment\n'
            '# f -C 97e14c2 fixup! a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.FixupInstruction)
        assert instruction.command() == "fixup"
        assert not instruction.enabled
        assert instruction.use_commit_message
        assert not instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'fixup! a comment'
        assert instruction.message() == 'fixup! a comment'
        assert instruction.instruction() == '# fixup -C 97e14c2 fixup! a comment'


def test_parse_fixup_reword():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'fixup -c 97e14c2 fixup! a comment\n'
            'f -c 97e14c2 fixup! a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.FixupInstruction)
        assert instruction.command() == "fixup"
        assert instruction.enabled
        assert not instruction.use_commit_message
        assert instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'fixup! a comment'
        assert instruction.message() == 'fixup! a comment'
        assert instruction.instruction() == 'fixup -c 97e14c2 fixup! a comment'


def test_parse_fixup_reword_disabled():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# fixup -c 97e14c2 fixup! a comment\n'
            '# f -c 97e14c2 fixup! a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.FixupInstruction)
        assert instruction.command() == "fixup"
        assert not instruction.enabled
        assert not instruction.use_commit_message
        assert instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'fixup! a comment'
        assert instruction.message() == 'fixup! a comment'
        assert instruction.instruction() == '# fixup -c 97e14c2 fixup! a comment'


def test_parse_break():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'break\n'
            'b\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.BreakInstruction)
        assert instruction.command() == "break"
        assert instruction.enabled
        assert instruction.message() is None
        assert instruction.instruction() == 'break'


def test_parse_break_disabled():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# break\n'
            '# b\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.BreakInstruction)
        assert instruction.command() == "break"
        assert not instruction.enabled
        assert instruction.message() is None
        assert instruction.instruction() == '# break'


def test_parse_label():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'label foo-bar\n'
            'l foo-bar\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.LabelInstruction)
        assert instruction.command() == "label"
        assert instruction.enabled
        assert instruction.label == 'foo-bar'
        assert instruction.message() is None
        assert instruction.instruction() == 'label foo-bar'


def test_parse_label_disabled():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# label foo-bar\n'
            '# l foo-bar\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.LabelInstruction)
        assert instruction.command() == "label"
        assert not instruction.enabled
        assert instruction.label == 'foo-bar'
        assert instruction.message() is None
        assert instruction.instruction() == '# label foo-bar'


def test_parse_branch():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# Branch foo\n'
        )
    )
    # fmt: on
    assert len(instructions) == 1

    for instruction in instructions:
        assert isinstance(instruction, rebase.BranchInstruction)
        assert instruction.command() is None
        assert instruction.branch == 'foo'
        assert instruction.reference() == 'foo'
        assert instruction.message() is None
        assert instruction.instruction() == '# Branch foo'


def test_parse_reset():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'reset foo-bar\n'
            't foo-bar\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.ResetInstruction)
        assert instruction.command() == "reset"
        assert instruction.enabled
        assert instruction.label == 'foo-bar'
        assert instruction.comment is None
        assert instruction.message() is None
        assert instruction.instruction() == 'reset foo-bar'


def test_parse_reset_disabled():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# reset foo-bar\n'
            '# t foo-bar\n'
        )
    )
    # fmt: on
    assert len(instructions) > 0

    for instruction in instructions:
        assert isinstance(instruction, rebase.ResetInstruction)
        assert instruction.command() == "reset"
        assert not instruction.enabled
        assert instruction.label == 'foo-bar'
        assert instruction.comment is None
        assert instruction.message() is None
        assert instruction.instruction() == '# reset foo-bar'


def test_parse_reset_comment():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'reset foo-bar # a comment\n'
            't foo-bar # a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) > 0

    for instruction in instructions:
        assert isinstance(instruction, rebase.ResetInstruction)
        assert instruction.command() == "reset"
        assert instruction.enabled
        assert instruction.label == 'foo-bar'
        assert instruction.comment == 'a comment'
        assert instruction.message() == 'a comment'
        assert instruction.instruction() == 'reset foo-bar # a comment'


def test_parse_reset_comment_disabled():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# reset foo-bar # a comment\n'
            '# t foo-bar # a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) > 0

    for instruction in instructions:
        assert isinstance(instruction, rebase.ResetInstruction)
        assert instruction.command() == "reset"
        assert not instruction.enabled
        assert instruction.label == 'foo-bar'
        assert instruction.comment == 'a comment'
        assert instruction.message() == 'a comment'
        assert instruction.instruction() == '# reset foo-bar # a comment'


def test_parse_merge():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'merge foo-bar # a comment\n'
            'm foo-bar # a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.MergeInstruction)
        assert instruction.command() == "merge"
        assert instruction.enabled
        assert not instruction.reword
        assert instruction.oid is None
        assert instruction.label == 'foo-bar'
        assert instruction.oneline == 'a comment'
        assert instruction.message() == 'a comment'
        assert instruction.instruction() == 'merge foo-bar # a comment'


def test_parse_merge_disabled():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# merge foo-bar # a comment\n'
            '# m foo-bar # a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.MergeInstruction)
        assert instruction.command() == "merge"
        assert not instruction.enabled
        assert not instruction.reword
        assert instruction.oid is None
        assert instruction.label == 'foo-bar'
        assert instruction.oneline == 'a comment'
        assert instruction.message() == 'a comment'
        assert instruction.instruction() == '# merge foo-bar # a comment'


def test_parse_merge_commit():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'merge -C 97e14c2 foo-bar\n'
            'm -C 97e14c2 foo-bar\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.MergeInstruction)
        assert instruction.command() == "merge"
        assert instruction.enabled
        assert not instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.label == 'foo-bar'
        assert instruction.oneline is None
        assert instruction.message() is None
        assert instruction.instruction() == 'merge -C 97e14c2 foo-bar'


def test_parse_merge_commit_disabled():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# merge -C 97e14c2 foo-bar\n'
            '# m -C 97e14c2 foo-bar\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.MergeInstruction)
        assert instruction.command() == "merge"
        assert not instruction.enabled
        assert not instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.label == 'foo-bar'
        assert instruction.oneline is None
        assert instruction.message() is None
        assert instruction.instruction() == '# merge -C 97e14c2 foo-bar'


def test_parse_merge_commit_reword():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'merge -c 97e14c2 foo-bar\n'
            'm -c 97e14c2 foo-bar\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.MergeInstruction)
        assert instruction.command() == "merge"
        assert instruction.enabled
        assert instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.label == 'foo-bar'
        assert instruction.oneline is None
        assert instruction.message() is None
        assert instruction.instruction() == 'merge -c 97e14c2 foo-bar'


def test_parse_merge_commit_reword_disabled():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# merge -c 97e14c2 foo-bar\n'
            '# m -c 97e14c2 foo-bar\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.MergeInstruction)
        assert instruction.command() == "merge"
        assert not instruction.enabled
        assert instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.label == 'foo-bar'
        assert instruction.oneline is None
        assert instruction.message() is None
        assert instruction.instruction() == '# merge -c 97e14c2 foo-bar'


def test_parse_update_ref():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'update-ref refs/head/foo\n'
            'u refs/head/foo\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.UpdateRefInstruction)
        assert instruction.command() == "update-ref"
        assert instruction.enabled
        assert instruction.branch == 'refs/head/foo'
        assert instruction.message() is None
        assert instruction.instruction() == 'update-ref refs/head/foo'


def test_parse_update_ref_disabled():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# update-ref refs/head/foo\n'
            '# u refs/head/foo\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.UpdateRefInstruction)
        assert instruction.command() == "update-ref"
        assert not instruction.enabled
        assert instruction.branch == 'refs/head/foo'
        assert instruction.message() is None
        assert instruction.instruction() == '# update-ref refs/head/foo'


def test_parse_grouping():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'label onto\n'
            '# Branch foo\n'
            'reset onto\n'
            'pick 97e14c2 a comment\n'
            'pick 97e14c3 b comment\n'
            'merge -C 97e14c4 onto\n'
            'pick 97e14c5 c comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 7

    assert instructions[0].group is None  # label
    assert instructions[1].group is None  # branch comment
    assert instructions[2].group is None  # reset
    group = instructions[2]
    assert instructions[3].group == group  # pick
    assert instructions[4].group == group  # pick
    assert instructions[5].group == group  # merge
    assert instructions[6].group is None  # pick


def test_parse_nested_grouping():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'label onto\n'
            '# Branch foo\n'
            'reset onto\n'
            'pick 97e14c2 a comment\n'
            'label bar\n'
            '# Branch bar\n'
            'reset bar # a comment\n'
            'pick 97e14c3 b comment\n'
            'merge -C 97e14c4 bar\n'
            'pick 97e14c5 c comment\n'
            'merge -C 97e14c6 foo\n'
            'pick 97e14c7 a comment\n'
        )
    )
    # fmt: on
    assert len(instructions) == 12

    assert instructions[0].group is None  # label
    assert instructions[1].group is None  # branch comment
    assert instructions[2].group is None  # reset
    first = instructions[2]
    assert instructions[3].group == first  # pick
    assert instructions[4].group == first  # label
    assert instructions[5].group == first  # branch comment
    assert instructions[6].group == first  # reset
    second = instructions[6]
    assert instructions[7].group == second  # pick
    assert instructions[8].group == second  # merge
    assert instructions[9].group == first  # pick
    assert instructions[10].group == first  # merge
    assert instructions[11].group is None  # pick
