"""Git rebase to-do instructions support."""
from __future__ import absolute_import, division, print_function, unicode_literals

import re
from abc import ABC, abstractmethod

# instructions
PICK = 'pick'
REWORD = 'reword'
EDIT = 'edit'
SQUASH = 'squash'
FIXUP = 'fixup'
EXEC = 'exec'
BREAK = 'break'
DROP = 'drop'
LABEL = 'label'
RESET = 'reset'
MERGE = 'merge'
UPDATE_REF = 'update-ref'


class RebaseInstructionParser(object):
    """Rebase instruction parser"""

    # abbreviations
    ABBREV = {
        'p': PICK,
        'r': REWORD,
        'e': EDIT,
        's': SQUASH,
        'f': FIXUP,
        'x': EXEC,
        'b': BREAK,
        'd': DROP,
        'l': LABEL,
        't': RESET,
        'm': MERGE,
        'u': UPDATE_REF,
    }

    @staticmethod
    def unabbrev(directive):
        return RebaseInstructionParser.ABBREV.get(directive, directive)

    def __init__(self, options=None):
        if options is None:
            options = dict()
        self.options = options

        comment_char = self.options.get('comment_char', '#')
        comment_matcher = r'^\s*(%s)?\s*' % re.escape(comment_char)

        # build dictionary of regular expressions by instruction class
        self._matchers = dict(
            [
                (re.compile(comment_matcher + cls_.REGEX), cls_)
                for _, cls_ in enumerate(RebaseInstruction.list())
            ]
        )

    def parse(self, text):
        """Parses git rebase to-do and returns the list of instructions"""
        return self._build(iter(text.splitlines()))

    def _build(self, lines, instructions=None, group=None):
        if instructions is None:
            instructions = []

        for line in lines:
            # skip blank lines
            if len(line) == 0:
                continue

            # find matching instruction type
            for _, (regex, cls_) in enumerate(self._matchers.items()):
                match = regex.match(line)
                if match:
                    instruction = cls_.new(group, match, self.options)
                    instructions.append(instruction)

                    # special handling: reset and merge instructions
                    # signify the start and end of a merged branch
                    if isinstance(instruction, ResetInstruction):
                        self._build(lines, instructions, instruction)
                    elif isinstance(instruction, MergeInstruction):
                        if group and group.label == instruction.label:
                            return instructions
                    break

        return instructions


class RebaseInstruction(ABC):
    """Abstract base class for rebase instructions"""

    @staticmethod
    def list():
        """List of supported instructions"""
        # NOTE: the list order is significant
        return (
            CommitInstruction,
            FixupInstruction,
            BreakInstruction,
            LabelInstruction,
            ResetInstruction,
            MergeInstruction,
            UpdateRefInstruction,
            BranchInstruction,
        )

    def __init__(self, group, enabled, options=None):
        self.group = group
        self.enabled = enabled
        self.options = dict() if options is None else options
        self.comment_char = self.options.get('comment_char', '#')

    @property
    def enabled(self):
        return self._enabled

    @enabled.setter
    def enabled(self, value):
        self._enabled = value

    @abstractmethod
    def command(self):
        pass

    def message(self):
        return None

    def is_commit(self):
        return False

    def reference(self):
        return None

    def instruction(self):
        if self.enabled:
            return ''
        return self.comment_char + ' '

    def actions(self):
        return [self.command()]

    def action_index(self):
        return 0


class CommitInstruction(RebaseInstruction):
    """Commit instruction, with actions to pick, reword, edit,
    squash and drop the commit."""

    # fmt: off
    REGEX = (
        r'(p|pick|r|reword|e|edit|s|squash|d|drop)'
        r'\s+([0-9a-f]{7,40})'
        r'\s+(.+)$'
    )
    # fmt: on

    ACTIONS = (
        PICK,
        REWORD,
        EDIT,
        SQUASH,
        DROP,
    )
    ACTIONS_IDX = dict([(action, idx) for idx, action in enumerate(ACTIONS)])

    @staticmethod
    def new(group, match, options):
        return CommitInstruction(
            group,
            match.group(1) is None,
            RebaseInstructionParser.unabbrev(match.group(2)),
            match.group(3),
            match.group(4),
            options,
        )

    def __init__(self, group, enabled, action, oid, summary, options):
        super().__init__(group, enabled, options)
        self.action = action
        self.oid = oid
        self.summary = summary

    @property
    def action(self):
        return self._action

    @action.setter
    def action(self, value):
        self._action = value

    def command(self):
        return self.action

    def is_commit(self):
        return True

    def reference(self):
        return self.oid

    def message(self):
        return self.summary

    def instruction(self):
        return '%s%s %s %s' % (
            super().instruction(),
            self.action,
            self.oid,
            self.summary,
        )

    def actions(self):
        return self.__class__.ACTIONS

    def action_index(self):
        return self.__class__.ACTIONS_IDX[self.action]


class FixupInstruction(RebaseInstruction):
    """Commit fixup instruction"""

    # TODO: figure out how a fixup can be dropped

    # fmt: off
    REGEX = (
        r'(f|fixup)'
        r'(\s+\-(c|C))?'
        r'\s+([0-9a-f]{7,40})'
        r'\s+(.+)$'
    )
    # fmt: on

    @staticmethod
    def new(group, match, options):
        return FixupInstruction(
            group,
            match.group(1) is None,
            match.group(4) == 'C',
            match.group(4) == 'c',
            match.group(5),
            match.group(6),
            options,
        )

    def __init__(
        self, group, enabled, use_commit_message, reword, oid, summary, options
    ):
        super().__init__(group, enabled, options)
        self.use_commit_message = use_commit_message
        self.reword = reword
        self.oid = oid
        self.summary = summary

    @property
    def use_commit_message(self):
        return self._use_commit_message

    @use_commit_message.setter
    def use_commit_message(self, value):
        self._use_commit_message = value

    @property
    def reword(self):
        return self._reword

    @reword.setter
    def reword(self, value):
        self._reword = value

    def command(self):
        return FIXUP

    def is_commit(self):
        return True

    def reference(self):
        return self.oid

    def message(self):
        return self.summary

    def instruction(self):
        modifier = ''
        if self.use_commit_message:
            modifier = '-C '
        if self.reword:
            modifier = '-c '

        return '%s%s %s%s %s' % (
            super().instruction(),
            FIXUP,
            modifier,
            self.oid,
            self.summary,
        )


class BreakInstruction(RebaseInstruction):
    """Break instruction"""

    # fmt: off
    REGEX = (
        r'(b|break)$'
    )

    # fmt: on

    @staticmethod
    def new(group, match, options):
        return BreakInstruction(group, match.group(1) is None, options)

    def command(self):
        return BREAK

    def instruction(self):
        return '%s%s' % (super().instruction(), BREAK)


class LabelInstruction(RebaseInstruction):
    """Label instruction"""

    # fmt: off
    REGEX = (
        r'(l|label)'
        r'\s+(.+)$'
    )

    # fmt: on

    @staticmethod
    def new(group, match, options):
        return LabelInstruction(group, match.group(1) is None, match.group(3), options)

    def __init__(self, group, enabled, label, options):
        super().__init__(group, enabled, options)
        self.label = label

    def command(self):
        return LABEL

    def reference(self):
        return self.label

    def instruction(self):
        return '%s%s %s' % (super().instruction(), LABEL, self.label)


class BranchInstruction(RebaseInstruction):
    """Branch instruction

    NOTE: Whilst it isn't an instruction per se, it represents the
    branch name which (sometimes) precedes a reset instruction.
    """

    # fmt: off
    REGEX = (
        r'Branch (.+)'
    )

    # fmt: on

    @staticmethod
    def new(group, match, options):
        return BranchInstruction(
            group,
            match.group(2),
            options,
        )

    def __init__(self, group, branch, options):
        super().__init__(group, True, options)
        self.branch = branch

    def command(self):
        return None

    def reference(self):
        return self.branch

    def instruction(self):
        return '%s Branch %s' % (self.comment_char, self.branch)


class ResetInstruction(RebaseInstruction):
    """Reset instruction"""

    # fmt: off
    REGEX = (
        r'(t|reset)'
        r'\s+([^\s]+)'
        r'(\s+\#\s+(.+))?$'
    )

    # fmt: on

    @staticmethod
    def new(group, match, options):
        return ResetInstruction(
            group,
            match.group(1) is None,
            match.group(3),
            match.group(5),
            options,
        )

    def __init__(self, group, enabled, label, comment, options):
        super().__init__(group, enabled, options)
        self.label = label
        self.comment = comment

    def command(self):
        return RESET

    def reference(self):
        return self.label

    def message(self):
        return self.comment

    def instruction(self):
        if self.comment:
            return '%s%s %s # %s' % (
                super().instruction(),
                RESET,
                self.label,
                self.comment,
            )
        return '%s%s %s' % (super().instruction(), RESET, self.label)


class MergeInstruction(RebaseInstruction):
    """Merge instruction"""

    # fmt: off
    REGEX = (
        r'(m|merge)'
        r'(\s+\-(c|C)\s+([0-9a-f]{7,40}))?'
        r'\s+([^\s]+)'
        r'(\s+\#\s+(.+))?$'
    )

    # fmt: on

    @staticmethod
    def new(group, match, options):
        return MergeInstruction(
            group,
            match.group(1) is None,
            match.group(4) == 'c',
            match.group(5),
            match.group(6),
            match.group(8),
            options,
        )

    def __init__(self, group, enabled, reword, oid, label, oneline, options):
        super().__init__(group, enabled, options)
        self.reword = reword
        self.oid = oid
        self.label = label
        self.oneline = oneline

    @property
    def reword(self):
        return self._reword

    @reword.setter
    def reword(self, value):
        self._reword = value

    def command(self):
        return MERGE

    def reference(self):
        return self.label

    def message(self):
        return self.oneline

    def instruction(self):
        oneline = ' # %s' % self.oneline if self.oneline else ''
        if self.oid:
            modifier = '-c ' if self.reword else '-C '
            return '%s%s %s%s %s%s' % (
                super().instruction(),
                MERGE,
                modifier,
                self.oid,
                self.label,
                oneline,
            )
        return '%s%s %s%s' % (super().instruction(), MERGE, self.label, oneline)


class UpdateRefInstruction(RebaseInstruction):
    """Update reference instruction"""

    # fmt: off
    REGEX = (
        r'(u|update-ref)'
        r'\s+(.+)$'
    )

    # fmt: on

    @staticmethod
    def new(group, match, options):
        return UpdateRefInstruction(
            group, match.group(1) is None, match.group(3), options
        )

    def __init__(self, group, enabled, branch, options):
        super().__init__(group, enabled, options)
        self.branch = branch

    def command(self):
        return UPDATE_REF

    def reference(self):
        return self.branch

    def instruction(self):
        return '%s%s %s' % (super().instruction(), UPDATE_REF, self.branch)


class ExecInstruction(RebaseInstruction):
    """Execute instruction"""

    # fmt: off
    REGEX = (
        r'(x|exec)'
        r'\s+(.+)$'
    )

    # fmt: on

    @staticmethod
    def new(group, match, options):
        return ExecInstruction(group, match.group(1) is None, match.group(2), options)

    def __init__(self, group, enabled, command, options):
        super().__init__(group, enabled, options)
        self.command = command

    def command(self):
        return EXEC

    def message(self):
        return self.command

    def instruction(self):
        return '%s%s %s' % (super().instruction(), EXEC, self.command)
