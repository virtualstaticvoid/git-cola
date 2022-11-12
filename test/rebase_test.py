"""Test the rebase module"""
from __future__ import absolute_import, division, print_function, unicode_literals

from cola import rebase
from .helper import raisesError


def test_unabbrev():
    assert rebase.unabbrev('p') == rebase.PICK
    assert rebase.unabbrev('r') == rebase.REWORD
    assert rebase.unabbrev('e') == rebase.EDIT
    assert rebase.unabbrev('s') == rebase.SQUASH
    assert rebase.unabbrev('f') == rebase.FIXUP
    assert rebase.unabbrev('x') == rebase.EXEC
    assert rebase.unabbrev('b') == rebase.BREAK
    assert rebase.unabbrev('d') == rebase.DROP
    assert rebase.unabbrev('l') == rebase.LABEL
    assert rebase.unabbrev('t') == rebase.RESET
    assert rebase.unabbrev('m') == rebase.MERGE
    assert rebase.unabbrev('u') == rebase.UPDATE_REF


def test_unabbrev_alt():
    assert rebase.unabbrev('pick') == rebase.PICK
    assert rebase.unabbrev('reword') == rebase.REWORD
    assert rebase.unabbrev('edit') == rebase.EDIT
    assert rebase.unabbrev('squash') == rebase.SQUASH
    assert rebase.unabbrev('fixup') == rebase.FIXUP
    assert rebase.unabbrev('exec') == rebase.EXEC
    assert rebase.unabbrev('break') == rebase.BREAK
    assert rebase.unabbrev('drop') == rebase.DROP
    assert rebase.unabbrev('label') == rebase.LABEL
    assert rebase.unabbrev('reset') == rebase.RESET
    assert rebase.unabbrev('merge') == rebase.MERGE
    assert rebase.unabbrev('update-ref') == rebase.UPDATE_REF


def test_parse_with_empty_string():
    assert rebase.RebaseInstructionParser().parse('') == []


def test_commit_instruction():
    instruction = rebase.CommitInstruction(
        True, rebase.PICK, '97e14c2', 'a comment', {}
    )

    def valid_assignment():
        instruction.command = rebase.EDIT

    assert not raisesError(ValueError, valid_assignment)

    def bad_assignment():
        instruction.command = rebase.UPDATE_REF

    assert raisesError(ValueError, bad_assignment)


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
        assert instruction.command == rebase.PICK
        assert instruction.enabled
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message == 'a comment'
        assert instruction.text == 'pick 97e14c2 a comment'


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
        assert instruction.command == rebase.PICK
        assert not instruction.enabled
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message == 'a comment'
        assert instruction.text == '# pick 97e14c2 a comment'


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
        assert instruction.command == rebase.REWORD
        assert instruction.enabled
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message == 'a comment'
        assert instruction.text == 'reword 97e14c2 a comment'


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
        assert instruction.command == rebase.REWORD
        assert not instruction.enabled
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message == 'a comment'
        assert instruction.text == '# reword 97e14c2 a comment'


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
        assert instruction.command == rebase.EDIT
        assert instruction.enabled
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message == 'a comment'
        assert instruction.text == 'edit 97e14c2 a comment'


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
        assert instruction.command == rebase.EDIT
        assert not instruction.enabled
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message == 'a comment'
        assert instruction.text == '# edit 97e14c2 a comment'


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
        assert instruction.command == rebase.SQUASH
        assert instruction.enabled
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message == 'a comment'
        assert instruction.text == 'squash 97e14c2 a comment'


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
        assert instruction.command == rebase.SQUASH
        assert not instruction.enabled
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message == 'a comment'
        assert instruction.text == '# squash 97e14c2 a comment'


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
        assert instruction.command == rebase.DROP
        assert instruction.enabled
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message == 'a comment'
        assert instruction.text == 'drop 97e14c2 a comment'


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
        assert instruction.command == rebase.DROP
        assert not instruction.enabled
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'a comment'
        assert instruction.message == 'a comment'
        assert instruction.text == '# drop 97e14c2 a comment'


# TODO: FixupInstruction.reword
# TODO: FixupInstruction.use_commit_message
# TODO: FixupInstruction command change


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
        assert instruction.command == rebase.FIXUP
        assert instruction.enabled
        assert not instruction.use_commit_message
        assert not instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'fixup! a comment'
        assert instruction.message == 'fixup! a comment'
        assert instruction.text == 'fixup 97e14c2 fixup! a comment'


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
        assert instruction.command == rebase.FIXUP
        assert not instruction.enabled
        assert not instruction.use_commit_message
        assert not instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'fixup! a comment'
        assert instruction.message == 'fixup! a comment'
        assert instruction.text == '# fixup 97e14c2 fixup! a comment'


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
        assert instruction.command == rebase.FIXUP
        assert instruction.enabled
        assert instruction.use_commit_message
        assert not instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'fixup! a comment'
        assert instruction.message == 'fixup! a comment'
        assert instruction.text == 'fixup -C 97e14c2 fixup! a comment'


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
        assert instruction.command == rebase.FIXUP
        assert not instruction.enabled
        assert instruction.use_commit_message
        assert not instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'fixup! a comment'
        assert instruction.message == 'fixup! a comment'
        assert instruction.text == '# fixup -C 97e14c2 fixup! a comment'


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
        assert instruction.command == rebase.FIXUP
        assert instruction.enabled
        assert not instruction.use_commit_message
        assert instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'fixup! a comment'
        assert instruction.message == 'fixup! a comment'
        assert instruction.text == 'fixup -c 97e14c2 fixup! a comment'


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
        assert instruction.command == rebase.FIXUP
        assert not instruction.enabled
        assert not instruction.use_commit_message
        assert instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.summary == 'fixup! a comment'
        assert instruction.message == 'fixup! a comment'
        assert instruction.text == '# fixup -c 97e14c2 fixup! a comment'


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
        assert instruction.command == rebase.BREAK
        assert instruction.enabled
        assert instruction.message is None
        assert instruction.text == 'break'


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
        assert instruction.command == rebase.BREAK
        assert not instruction.enabled
        assert instruction.message is None
        assert instruction.text == '# break'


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
        assert instruction.command == rebase.LABEL
        assert instruction.enabled
        assert instruction.label == 'foo-bar'
        assert instruction.message is None
        assert instruction.text == 'label foo-bar'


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
        assert instruction.command == rebase.LABEL
        assert not instruction.enabled
        assert instruction.label == 'foo-bar'
        assert instruction.message is None
        assert instruction.text == '# label foo-bar'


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
        assert instruction.command is None
        assert instruction.branch == 'foo'
        assert instruction.reference is None
        assert instruction.message == 'Branch foo'
        assert instruction.text == '# Branch foo'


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
        assert instruction.command == rebase.RESET
        assert instruction.enabled
        assert instruction.label == 'foo-bar'
        assert instruction.comment is None
        assert instruction.message is None
        assert instruction.text == 'reset foo-bar'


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
        assert instruction.command == rebase.RESET
        assert not instruction.enabled
        assert instruction.label == 'foo-bar'
        assert instruction.comment is None
        assert instruction.message is None
        assert instruction.text == '# reset foo-bar'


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
        assert instruction.command == rebase.RESET
        assert instruction.enabled
        assert instruction.label == 'foo-bar'
        assert instruction.comment == 'a comment'
        assert instruction.message == 'a comment'
        assert instruction.text == 'reset foo-bar # a comment'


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
        assert instruction.command == rebase.RESET
        assert not instruction.enabled
        assert instruction.label == 'foo-bar'
        assert instruction.comment == 'a comment'
        assert instruction.message == 'a comment'
        assert instruction.text == '# reset foo-bar # a comment'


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
        assert instruction.command == rebase.MERGE
        assert instruction.enabled
        assert not instruction.reword
        assert instruction.oid is None
        assert instruction.label == 'foo-bar'
        assert instruction.oneline == 'a comment'
        assert instruction.message == 'a comment'
        assert instruction.text == 'merge foo-bar # a comment'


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
        assert instruction.command == rebase.MERGE
        assert not instruction.enabled
        assert not instruction.reword
        assert instruction.oid is None
        assert instruction.label == 'foo-bar'
        assert instruction.oneline == 'a comment'
        assert instruction.message == 'a comment'
        assert instruction.text == '# merge foo-bar # a comment'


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
        assert instruction.command == rebase.MERGE
        assert instruction.enabled
        assert not instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.label == 'foo-bar'
        assert instruction.oneline is None
        assert instruction.message is None
        assert instruction.text == 'merge -C 97e14c2 foo-bar'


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
        assert instruction.command == rebase.MERGE
        assert not instruction.enabled
        assert not instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.label == 'foo-bar'
        assert instruction.oneline is None
        assert instruction.message is None
        assert instruction.text == '# merge -C 97e14c2 foo-bar'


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
        assert instruction.command == rebase.MERGE
        assert instruction.enabled
        assert instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.label == 'foo-bar'
        assert instruction.oneline is None
        assert instruction.message is None
        assert instruction.text == 'merge -c 97e14c2 foo-bar'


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
        assert instruction.command == rebase.MERGE
        assert not instruction.enabled
        assert instruction.reword
        assert instruction.oid == '97e14c2'
        assert instruction.label == 'foo-bar'
        assert instruction.oneline is None
        assert instruction.message is None
        assert instruction.text == '# merge -c 97e14c2 foo-bar'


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
        assert instruction.command == rebase.UPDATE_REF
        assert instruction.enabled
        assert instruction.branch == 'refs/head/foo'
        assert instruction.message == 'refs/head/foo'
        assert instruction.text == 'update-ref refs/head/foo'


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
        assert instruction.command == rebase.UPDATE_REF
        assert not instruction.enabled
        assert instruction.branch == 'refs/head/foo'
        assert instruction.message == 'refs/head/foo'
        assert instruction.text == '# update-ref refs/head/foo'


def test_parse_exec():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            'exec /usr/bin/ls\n'
            'x /usr/bin/ls\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.ExecInstruction)
        assert instruction.command == rebase.EXEC
        assert instruction.enabled
        assert instruction.shell_command == '/usr/bin/ls'
        assert instruction.message == '/usr/bin/ls'
        assert instruction.text == 'exec /usr/bin/ls'


def test_parse_exec_disabled():
    # fmt: off
    instructions = rebase.RebaseInstructionParser().parse(
        (
            '# exec /usr/bin/ls\n'
            '# x /usr/bin/ls\n'
        )
    )
    # fmt: on
    assert len(instructions) == 2

    for instruction in instructions:
        assert isinstance(instruction, rebase.ExecInstruction)
        assert instruction.command == rebase.EXEC
        assert not instruction.enabled
        assert instruction.shell_command == '/usr/bin/ls'
        assert instruction.message == '/usr/bin/ls'
        assert instruction.text == '# exec /usr/bin/ls'
