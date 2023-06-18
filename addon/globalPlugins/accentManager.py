"""Windows international keyboard is a pain to use because alt+shift will randomly trigger, causing the keyboard to change and breaking alt+tab.
Fix it with an NVDA specific method for inserting accented chars, so that I can type peoples names correctly.
"""
import api
import controlTypes
import core
import globalPluginHandler
import ui
import globalVars
from scriptHandler import script
from mathPres import MathInteractionNVDAObject as FakeUi
from core import callLater
import brailleInput
from inputCore import InputGesture

#hack: Abuse math content registration to move focus to an object that can take our layered scripts.
class AccentFakeUi(FakeUi):
    role=controlTypes.role.Role.MENUITEM
    name = 'Acute'
    description='Press up/down to find a type of accent, then type the char to modify with accents.'
    #add more here when needed.
    charTypes = ['acute', 'tilde', 'grave']
    curType = 0
    
    def __init__(self, *args, **kwargs):
        super().__init__()
        self.buffer = []
        self.caps = False
    
    @script(gesture="kb:upArrow")
    def script_previousCharType(self, gesture):
        self.curType = (self.curType - 1 + len(self.charTypes) ) % len(self.charTypes)
        self.name = self.charTypes[self.curType]
        self.reportFocus()

    @script(gesture='kb:downArrow')
    def script_nextCharType(self, gesture):
        self.curType = (self.curType + 1) % len(self.charTypes)
        self.name = self.charTypes[self.curType]
        self.reportFocus()

    @script(gesture='kb:nvda+c')
    def script_cap(self, gesture):
        self.caps = not self.caps
        ui.message(('caps on' if self.caps else 'caps off'))

    def sendChar(self, ch):
        self.buffer += ch
        ui.message(('cap' if self.caps else '') + ch)

    def event_loseFocus(self):
        core.callLater(10, brailleInput.handler.sendChars(self.buffer)) #type: ignore

    def getScript(self, gesture):
        script = super().getScript(gesture)
        if not script:
            # Don't send anything passed  the fake UI that is not bound.
            return lambda gesture:None
        return script

    @script(gesture='kb:backspace')
    def script_remove(self, gesture):
        if not self.buffer:
            ui.message('nothing to delete')
            return
        ui.message('%s deleted' % self.buffer[-1])
        self.buffer = self.buffer[:-1]

    @script(gesture=        'kb:a')
    def script_a(self, gesture: InputGesture):
        ct = self.curType
        if ct == 0:
            self.sendChar(('Á' if self.caps else 'á'))
        elif ct == 1:
            self.sendChar(('Ã' if self.caps else 'ã'))
        elif ct == 2:
            self.sendChar(('À' if self.caps else 'à'))

    @script(gesture='kb:e')
    def script_e(self, gesture):
        ct = self.curType
        if ct == 0:
            self.sendChar(('É' if self.caps else 'é'))
        elif ct == 1:
            ui.message('invalid')
        elif ct == 2:
            self.sendChar(('È' if self.caps else 'è'))

    @script(gesture='kb:i')
    def script_i(self, gesture):
        ct = self.curType
        if ct == 0:
            self.sendChar(('Í' if self.caps else 'í'))
        elif ct == 1:
            ui.message('invalid')
        elif ct == 2:
            self.sendChar(('Ì' if self.caps else 'ì'))

    @script(gesture='kb:n')
    def script_n(self, gesture):
        ct = self.curType
        if ct == 0:
            ui.message('invalid')
        elif ct == 1:
            self.sendChar(('Ñ' if self.caps else 'ñ'))
        elif ct == 2:
            ui.message('invalid')

    @script(gesture='kb:o')
    def script_o(self, gesture):
        ct = self.curType
        if ct == 0:
            self.sendChar(('Ó' if self.caps else 'ó'))
        elif ct == 1:
            self.sendChar(('Õ' if self.caps else 'õ'))
        elif ct == 2:
            self.sendChar(('Ò' if self.caps else 'ò'))

    @script(gesture='kb:u')
    def script_u(self, gesture):
        ct = self.curType
        if ct == 0:
            self.sendChar(('Ú' if self.caps else 'ú'))
        elif ct == 1:
            ui.message('invalid')
        elif ct == 2:
            self.sendChar(('Ù' if self.caps else 'ù'))

class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    @script(gesture='kb:nvda+/',
    category='accent manager',
    description='Insert accented chars')
    def script_insert_accented_chars(self, gesture):
        newUi = AccentFakeUi()
        newUi.setFocus()
