"""Git rebase to-do instructions support."""
from __future__ import absolute_import, division, print_function, unicode_literals

import re
from abc import ABC, abstractmethod

# commands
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

# command abbreviations
_ABBREV = {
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


def unabbrev(command):
    """Converts the given command, which may be abbreviated,
    to it's full command text"""
    return _ABBREV.get(command, command)


class RebaseInstructionParser(object):
    """Git rebase to-do parser"""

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
        """Parses the given text and returns the list of instructions"""
        instructions = []

        for line in text.splitlines():
            if len(line) == 0:
                continue

            # find matching instruction type
            for _, (regex, cls_) in enumerate(self._matchers.items()):
                match = regex.match(line)
                if match:
                    instructions.append(cls_.new(match, self.options))

        return instructions


class RebaseInstruction(ABC):
    """Abstract base class for instructions"""

    @staticmethod
    def list():
        """List of supported instructions"""
        # NOTE: the order is significant
        return (
            CommitInstruction,
            FixupInstruction,
            BreakInstruction,
            LabelInstruction,
            BranchInstruction,
            ResetInstruction,
            MergeInstruction,
            UpdateRefInstruction,
            ExecInstruction,
        )

    def __init__(self, enabled, options=None):
        self.enabled = enabled
        self.options = dict() if options is None else options
        self.comment_char = self.options.get('comment_char', '#')

    @property
    def enabled(self):
        """Is the instruction enabled?"""
        return self._enabled

    @enabled.setter
    def enabled(self, value):
        """Enables or disables the instruction"""
        self._enabled = value

    @property
    @abstractmethod
    def command(self):
        """Command represented by the instruction.
        The method must be implemented by derivative classes"""

    @property
    def message(self):
        """Message of the instruction. Can include the commit message, branch
        name or other information"""
        return None

    @property
    def reference(self):
        """Refers to a reference for the instruction, such as the commit SHA,
        branch name or label"""
        return None

    @property
    def text(self):
        """Returns the textual representation of the instruction"""
        if self.enabled:
            return ''
        return self.comment_char + ' '

    @property
    def is_commit(self):
        """Helper for determining whether the instruction results in
        a commit"""
        return False

    @property
    def commands(self):
        """Helper for the list of commands supported by the instruction"""
        return [self.command]

    @property
    def command_index(self):
        """Helper to get the current index of the command of the instruction"""
        return 0


class CommitInstruction(RebaseInstruction):
    """Commit instruction, with commands to pick, reword, edit,
    squash and drop the commit.

    Instructions come in the following forms:

    * pick <commit-sha> <comment>
    * p <commit-sha> <comment>
    * reword <commit-sha> <comment>
    * r <commit-sha> <comment>
    * edit <commit-sha> <comment>
    * e <commit-sha> <comment>
    * squash <commit-sha> <comment>
    * drop <commit-sha> <comment>
    * d <commit-sha> <comment>
    """

    # fmt: off
    REGEX = (
        r'(p|pick|r|reword|e|edit|s|squash|d|drop)'
        r'\s+([0-9a-f]{7,40})'
        r'\s+(.+)$'
    )
    # fmt: on

    # permitted commands
    _COMMANDS = (
        PICK,
        REWORD,
        EDIT,
        SQUASH,
        DROP,
    )
    _COMMANDS_IDX = dict([(command, idx) for idx, command in enumerate(_COMMANDS)])

    @staticmethod
    def new(match, options):
        return CommitInstruction(
            match.group(1) is None,
            unabbrev(match.group(2)),
            match.group(3),
            match.group(4),
            options,
        )

    def __init__(self, enabled, command, oid, summary, options):
        super().__init__(enabled, options)
        self.command = command
        self.oid = oid
        self.summary = summary

    @property
    def command(self):
        return self._command

    @command.setter
    def command(self, value):
        if CommitInstruction._COMMANDS_IDX.get(value) is None:
            raise ValueError('"%s" is not a valid command' % value)
        self._command = value

    @property
    def is_commit(self):
        return True

    @property
    def reference(self):
        return self.oid

    @property
    def message(self):
        return self.summary

    @property
    def text(self):
        return '%s%s %s %s' % (
            super().text,
            self.command,
            self.oid,
            self.summary,
        )

    @property
    def commands(self):
        return CommitInstruction._COMMANDS

    @property
    def command_index(self):
        return CommitInstruction._COMMANDS_IDX[self.command]


class FixupInstruction(RebaseInstruction):
    """Commit fixup instruction

    Instructions come in the following forms:

    * fixup [-C | -c] <commit-sha> <comment>
    * f [-C | -c] <commit-sha> <comment>

    -C keeps the original commit message
    -c rewords the commit message
    """

    # fmt: off
    REGEX = (
        r'(f|fixup)'
        r'(\s+\-(c|C))?'
        r'\s+([0-9a-f]{7,40})'
        r'\s+(.+)$'
    )

    # permitted commands
    _COMMANDS = (
        FIXUP,
        DROP,
    )
    _COMMANDS_IDX = dict([(command, idx) for idx, command in enumerate(_COMMANDS)])

    # fmt: on

    @staticmethod
    def new(match, options=None):
        return FixupInstruction(
            match.group(1) is None,
            match.group(4) == 'C',
            match.group(4) == 'c',
            match.group(5),
            match.group(6),
            options,
        )

    def __init__(self, enabled, use_commit_message, reword, oid, summary, options=None):
        super().__init__(enabled, options)
        self.command = FIXUP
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
        if value:
            self.use_commit_message = False

    @property
    def command(self):
        return self._command

    @command.setter
    def command(self, value):
        if FixupInstruction._COMMANDS_IDX.get(value) is None:
            raise ValueError('"%s" is not a valid command' % value)
        self._command = value

    @property
    def is_commit(self):
        return True

    @property
    def reference(self):
        return self.oid

    @property
    def message(self):
        return self.summary

    @property
    def text(self):
        if self.command == DROP:
            return '%s%s %s %s' % (super().text, DROP, self.oid, self.summary)

        modifier = ''
        if self.use_commit_message:
            modifier = '-C '
        if self.reword:
            modifier = '-c '

        return '%s%s %s%s %s' % (
            super().text,
            FIXUP,
            modifier,
            self.oid,
            self.summary,
        )

    @property
    def commands(self):
        return FixupInstruction._COMMANDS

    @property
    def command_index(self):
        return FixupInstruction._COMMANDS_IDX[self.command]


class BreakInstruction(RebaseInstruction):
    """Break instruction

    Instructions come in the following forms:

    * break
    * b
    """

    # fmt: off
    REGEX = (
        r'(b|break)$'
    )

    # fmt: on

    @staticmethod
    def new(match, options=None):
        return BreakInstruction(match.group(1) is None, options)

    @property
    def command(self):
        return BREAK

    @property
    def text(self):
        return '%s%s' % (super().text, BREAK)


class LabelInstruction(RebaseInstruction):
    """Label instruction

    Instructions come in the following forms:

    * label <label>
    * l <label>
    """

    # fmt: off
    REGEX = (
        r'(l|label)'
        r'\s+(.+)$'
    )

    # fmt: on

    @staticmethod
    def new(match, options=None):
        return LabelInstruction(match.group(1) is None, match.group(3), options)

    def __init__(self, enabled, label, options=None):
        super().__init__(enabled, options)
        self.label = label

    @property
    def command(self):
        return LABEL

    @property
    def reference(self):
        return self.label

    @property
    def text(self):
        return '%s%s %s' % (super().text, LABEL, self.label)


class BranchInstruction(RebaseInstruction):
    """Branch instruction

    NOTE: Whilst it isn't an instruction per se, it represents the
    branch name which (sometimes) precedes a reset instruction.

    Instructions come in the following forms:

    * # Branch <branch-name>
    """

    # fmt: off
    REGEX = (
        r'Branch (.+)'
    )

    # fmt: on

    @staticmethod
    def new(match, options=None):
        return BranchInstruction(
            match.group(2),
            options,
        )

    def __init__(self, branch, options=None):
        super().__init__(True, options)
        self.branch = branch

    @property
    def command(self):
        return None

    @property
    def message(self):
        return 'Branch %s' % self.branch

    @property
    def text(self):
        return '%s Branch %s' % (self.comment_char, self.branch)

    @property
    def commands(self):
        return None


class ResetInstruction(RebaseInstruction):
    """Reset instruction

    Instructions come in the following forms:

    * reset <label>[ # <comment>]
    * t <label>[ # <comment>]

    NOTE: The configured Git comment character doesn't apply the comment.
    """

    # fmt: off
    REGEX = (
        r'(t|reset)'
        r'\s+([^\s]+)'
        r'(\s+\#\s+(.+))?$'
    )

    # fmt: on

    @staticmethod
    def new(match, options=None):
        return ResetInstruction(
            match.group(1) is None,
            match.group(3),
            match.group(5),
            options,
        )

    def __init__(self, enabled, label, comment, options=None):
        super().__init__(enabled, options)
        self.label = label
        self.comment = comment

    @property
    def command(self):
        return RESET

    @property
    def reference(self):
        return self.label

    @property
    def message(self):
        return self.comment

    @property
    def text(self):
        if self.comment:
            return '%s%s %s # %s' % (
                super().text,
                RESET,
                self.label,
                self.comment,
            )
        return '%s%s %s' % (super().text, RESET, self.label)


class MergeInstruction(RebaseInstruction):
    """Merge instruction

    Instructions come in the following forms:

    * merge [-C <commit-sha> | -c <commit-sha>] <label>[ # <comment>]
    * m [-C <commit-sha> | -c <commit-sha>] <label>[ # <comment>]

    -C keeps the original merge commit message
    -c rewords the commit message

    NOTE: The configured Git comment character doesn't apply the comment.
    """

    # fmt: off
    REGEX = (
        r'(m|merge)'
        r'(\s+\-(c|C)\s+([0-9a-f]{7,40}))?'
        r'\s+([^\s]+)'
        r'(\s+\#\s+(.+))?$'
    )

    # fmt: on

    @staticmethod
    def new(match, options=None):
        return MergeInstruction(
            match.group(1) is None,
            match.group(4) == 'c',
            match.group(5),
            match.group(6),
            match.group(8),
            options,
        )

    def __init__(self, enabled, reword, oid, label, oneline, options=None):
        super().__init__(enabled, options)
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

    @property
    def command(self):
        return MERGE

    @property
    def reference(self):
        return self.label

    @property
    def message(self):
        return self.oneline

    @property
    def text(self):
        oneline = ' # %s' % self.oneline if self.oneline else ''
        if self.oid:
            modifier = '-c ' if self.reword else '-C '
            return '%s%s %s%s %s%s' % (
                super().text,
                MERGE,
                modifier,
                self.oid,
                self.label,
                oneline,
            )
        return '%s%s %s%s' % (super().text, MERGE, self.label, oneline)


class UpdateRefInstruction(RebaseInstruction):
    """Update reference instruction

    Instructions come in the following forms:

    * update-ref <ref>
    * u <ref>
    """

    # fmt: off
    REGEX = (
        r'(u|update-ref)'
        r'\s+(.+)$'
    )

    # fmt: on

    @staticmethod
    def new(match, options=None):
        return UpdateRefInstruction(match.group(1) is None, match.group(3), options)

    def __init__(self, enabled, branch, options=None):
        super().__init__(enabled, options)
        self.branch = branch

    @property
    def command(self):
        return UPDATE_REF

    @property
    def message(self):
        return self.branch

    @property
    def text(self):
        return '%s%s %s' % (super().text, UPDATE_REF, self.branch)


class ExecInstruction(RebaseInstruction):
    """Execute instruction

    Instructions come in the following forms:

    * exec <shell-command>
    * x <shell-command>
    """

    # fmt: off
    REGEX = (
        r'(x|exec)'
        r'\s+(.+)$'
    )

    # fmt: on

    @staticmethod
    def new(match, options=None):
        return ExecInstruction(match.group(1) is None, match.group(3), options)

    def __init__(self, enabled, shell_command, options=None):
        super().__init__(enabled, options)
        self.shell_command = shell_command

    @property
    def command(self):
        return EXEC

    @property
    def message(self):
        return self.shell_command

    @property
    def text(self):
        return '%s%s %s' % (super().text, EXEC, self.shell_command)
