#!/usr/bin/env python3
"""
app.py — Interfaccia nativa Cocoa/AppKit via PyObjC (post-processore).

Solo presentazione. La logica di dominio vive in giustifica.py (file IDENTICO
alla versione Linux). Autore: B. Raucci.

Convenzioni PyObjC:
- Le azioni reali terminano con '_' e NON sono decorate.
- Ogni helper/costruttore UI e' decorato @objc.python_method.
- Si usa SEMPRE NSApplication.sharedApplication(), mai il globale NSApp.
"""

import os
import objc
from AppKit import (
    NSApplication, NSWindow, NSView, NSScrollView, NSTextView,
    NSButton, NSStepper, NSTextField, NSSplitView, NSFont, NSImage,
    NSPasteboard, NSPasteboardTypeString, NSMenu, NSMenuItem,
    NSOpenPanel, NSSavePanel,
    NSApplicationActivationPolicyRegular,
    NSWindowStyleMaskTitled, NSWindowStyleMaskClosable,
    NSWindowStyleMaskMiniaturizable, NSWindowStyleMaskResizable,
    NSBackingStoreBuffered, NSControlStateValueOn, NSControlStateValueOff,
    NSViewWidthSizable, NSViewHeightSizable, NSViewMinXMargin, NSViewMinYMargin,
    NSModalResponseOK, NSNoBorder,
)
from Foundation import NSObject, NSMakeRect, NSMakeSize, NSAttributedString

import giustifica

APP_NAME = "Lettera72"
VERSIONE = "1.1.0"
AUTORE = "B. Raucci"
BARRA_H = 52.0
MARGINE = 12.0
GRANDE = 1.0e7   # "infinito" pratico per i contenitori di testo


class AppDelegate(NSObject):

    # --- ciclo di vita (selettori reali) ------------------------------------
    def applicationDidFinishLaunching_(self, notification):
        self.larghezza = giustifica.LARGHEZZA_DEFAULT
        self._imposta_icona()
        self._costruisci_menu()
        self._costruisci_finestra()
        self._ricalcola()
        NSApplication.sharedApplication().activateIgnoringOtherApps_(True)

    def applicationShouldTerminateAfterLastWindowClosed_(self, sender):
        return True

    # --- personalizzazione --------------------------------------------------
    @objc.python_method
    def _percorso_icona(self):
        base = os.path.dirname(os.path.abspath(__file__))
        icns = os.path.join(base, "assets", "icon.icns")
        return icns if os.path.exists(icns) else None

    @objc.python_method
    def _imposta_icona(self):
        # Icona del Dock e del pannello Informazioni anche in esecuzione da sorgenti.
        p = self._percorso_icona()
        if p:
            img = NSImage.alloc().initWithContentsOfFile_(p)
            if img:
                NSApplication.sharedApplication().setApplicationIconImage_(img)

    # --- costruzione finestra ----------------------------------------------
    @objc.python_method
    def _costruisci_finestra(self):
        L, H = 1200.0, 700.0
        stile = (NSWindowStyleMaskTitled | NSWindowStyleMaskClosable
                 | NSWindowStyleMaskMiniaturizable | NSWindowStyleMaskResizable)
        self.window = NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
            NSMakeRect(0, 0, L, H), stile, NSBackingStoreBuffered, False)
        self.window.setTitle_(APP_NAME)
        self.window.setMinSize_(NSMakeSize(760, 460))
        self.window.setDelegate_(self)
        self.window.center()

        contenuto = self.window.contentView()

        self.barra = NSView.alloc().initWithFrame_(NSMakeRect(0, H - BARRA_H, L, BARRA_H))
        self.barra.setAutoresizingMask_(NSViewWidthSizable | NSViewMinYMargin)
        contenuto.addSubview_(self.barra)

        x = MARGINE
        etichetta = NSTextField.labelWithString_("Colonne:")
        etichetta.setFrame_(NSMakeRect(x, 17, 62, 20)); x += 64
        self.barra.addSubview_(etichetta)

        self.campo_larghezza = NSTextField.labelWithString_(str(self.larghezza))
        self.campo_larghezza.setFont_(NSFont.boldSystemFontOfSize_(13))
        self.campo_larghezza.setFrame_(NSMakeRect(x, 17, 30, 20)); x += 34
        self.barra.addSubview_(self.campo_larghezza)

        self.stepper = NSStepper.alloc().initWithFrame_(NSMakeRect(x, 13, 19, 28)); x += 31
        self.stepper.setMinValue_(giustifica.LARGHEZZA_MIN)
        self.stepper.setMaxValue_(giustifica.LARGHEZZA_MAX)
        self.stepper.setIncrement_(1)
        self.stepper.setValueWraps_(False)
        self.stepper.setIntValue_(self.larghezza)
        self.stepper.setTarget_(self)
        self.stepper.setAction_("larghezzaCambiata:")
        self.barra.addSubview_(self.stepper)

        self.cb_giust = self._checkbox("Giustifica", NSControlStateValueOn, x, 100); x += 104
        self.cb_cita = self._checkbox("Citazione (>)", NSControlStateValueOff, x, 118); x += 122
        self.cb_spezza = self._checkbox("Spezza parole lunghe", NSControlStateValueOff, x, 178)

        self.btn_copia = NSButton.buttonWithTitle_target_action_("Copia", self, "copia:")
        self.btn_copia.setFrame_(NSMakeRect(L - 100 - MARGINE, 12, 100, 28))
        self.btn_copia.setAutoresizingMask_(NSViewMinXMargin)
        self.barra.addSubview_(self.btn_copia)

        self.split = NSSplitView.alloc().initWithFrame_(NSMakeRect(0, 0, L, H - BARRA_H))
        self.split.setVertical_(True)
        self.split.setAutoresizingMask_(NSViewWidthSizable | NSViewHeightSizable)
        self.scroll_in, self.vista_in = self._crea_textview(True, False, avvolgi=True)
        self.vista_in.setDelegate_(self)
        self.scroll_out, self.vista_out = self._crea_textview(False, True, avvolgi=False)
        self.split.addSubview_(self.scroll_in)
        self.split.addSubview_(self.scroll_out)
        contenuto.addSubview_(self.split)

        self.window.makeKeyAndOrderFront_(None)
        self.split.adjustSubviews()
        self.split.setPosition_ofDividerAtIndex_(L / 2.0, 0)

    @objc.python_method
    def _checkbox(self, titolo, stato, x, larghezza):
        cb = NSButton.checkboxWithTitle_target_action_(titolo, self, "ricalcola:")
        cb.setState_(stato)
        cb.setFrame_(NSMakeRect(x, 15, larghezza, 24))
        self.barra.addSubview_(cb)
        return cb

    @objc.python_method
    def _crea_textview(self, editabile, mono, avvolgi):
        scroll = NSScrollView.alloc().initWithFrame_(NSMakeRect(0, 0, 560, 560))
        scroll.setHasVerticalScroller_(True)
        scroll.setHasHorizontalScroller_(not avvolgi)
        scroll.setAutohidesScrollers_(True)
        scroll.setBorderType_(NSNoBorder)
        scroll.setDrawsBackground_(True)

        dim = scroll.contentSize()
        tv = NSTextView.alloc().initWithFrame_(NSMakeRect(0, 0, dim.width, dim.height))
        tv.setEditable_(editabile)
        tv.setSelectable_(True)
        tv.setRichText_(False)
        tv.setAllowsUndo_(True)
        tv.setMinSize_(NSMakeSize(0.0, 0.0))
        tv.setMaxSize_(NSMakeSize(GRANDE, GRANDE))
        tv.setVerticallyResizable_(True)
        tv.setTextContainerInset_(NSMakeSize(6, 8))
        tv.setFont_(NSFont.monospacedSystemFontOfSize_weight_(12.0, 0.0) if mono
                    else NSFont.systemFontOfSize_(13.0))

        contenitore = tv.textContainer()
        if avvolgi:  # sorgente: a capo seguendo la larghezza del pannello
            tv.setHorizontallyResizable_(False)
            tv.setAutoresizingMask_(NSViewWidthSizable)
            contenitore.setWidthTracksTextView_(True)
            contenitore.setContainerSize_(NSMakeSize(dim.width, GRANDE))
        else:        # uscita: niente a capo; la text view si dimensiona da se'
            tv.setHorizontallyResizable_(True)
            tv.setAutoresizingMask_(0)   # NSViewNotSizable: nessun vincolo ridondante
            contenitore.setWidthTracksTextView_(False)
            contenitore.setContainerSize_(NSMakeSize(GRANDE, GRANDE))

        scroll.setDocumentView_(tv)
        return scroll, tv

    @objc.python_method
    def _costruisci_menu(self):
        app = NSApplication.sharedApplication()
        barra = NSMenu.alloc().init()

        voce_app = NSMenuItem.alloc().init()
        barra.addItem_(voce_app)
        menu_app = NSMenu.alloc().init()
        info = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
            f"Informazioni su {APP_NAME}", "mostraInfo:", "")
        info.setTarget_(self)
        menu_app.addItem_(info)
        menu_app.addItem_(NSMenuItem.separatorItem())
        menu_app.addItem_(NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
            f"Esci da {APP_NAME}", "terminate:", "q"))
        voce_app.setSubmenu_(menu_app)

        voce_file = NSMenuItem.alloc().init()
        barra.addItem_(voce_file)
        menu_file = NSMenu.alloc().initWithTitle_("File")
        for titolo, sel, tasto in (("Apri…", "apri:", "o"), ("Salva risultato…", "salva:", "s")):
            it = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(titolo, sel, tasto)
            it.setTarget_(self)
            menu_file.addItem_(it)
        voce_file.setSubmenu_(menu_file)

        voce_mod = NSMenuItem.alloc().init()
        barra.addItem_(voce_mod)
        menu_mod = NSMenu.alloc().initWithTitle_("Modifica")
        for titolo, sel, tasto in (
            ("Annulla", "undo:", "z"), ("Ripeti", "redo:", "Z"),
            (None, None, None),
            ("Taglia", "cut:", "x"), ("Copia", "copy:", "c"),
            ("Incolla", "paste:", "v"), ("Seleziona tutto", "selectAll:", "a"),
        ):
            if titolo is None:
                menu_mod.addItem_(NSMenuItem.separatorItem())
            else:
                menu_mod.addItem_(NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
                    titolo, sel, tasto))
        voce_mod.setSubmenu_(menu_mod)

        app.setMainMenu_(barra)

    # --- calcolo ------------------------------------------------------------
    @objc.python_method
    def _ricalcola(self):
        testo = str(self.vista_in.string() or "")
        risultato = giustifica.giustifica(
            testo, self.larghezza,
            allinea=self.cb_giust.state() == NSControlStateValueOn,
            spezza_lunghe=self.cb_spezza.state() == NSControlStateValueOn,
            prefisso="> " if self.cb_cita.state() == NSControlStateValueOn else "",
        )
        self.vista_out.setString_(risultato)

    # --- AZIONI e DELEGATE (selettori reali) --------------------------------
    def larghezzaCambiata_(self, stepper):
        self.larghezza = int(stepper.intValue())
        self.campo_larghezza.setStringValue_(str(self.larghezza))
        self._ricalcola()

    def ricalcola_(self, sender):
        self._ricalcola()

    def textDidChange_(self, notification):
        self._ricalcola()

    def copia_(self, sender):
        pb = NSPasteboard.generalPasteboard()
        pb.clearContents()
        pb.setString_forType_(str(self.vista_out.string() or ""), NSPasteboardTypeString)

    def mostraInfo_(self, sender):
        crediti = NSAttributedString.alloc().initWithString_(
            "Compositore di testo monospazio giustificato\n"
            "per email in testo semplice.\n\nhttps://github.com/braucci")
        opzioni = {
            "ApplicationName": APP_NAME,
            "ApplicationVersion": f"versione {VERSIONE} — {AUTORE}",
            "Version": VERSIONE,
            "Credits": crediti,
        }
        NSApplication.sharedApplication().orderFrontStandardAboutPanelWithOptions_(opzioni)

    def apri_(self, sender):
        panel = NSOpenPanel.openPanel()
        panel.setCanChooseFiles_(True)
        panel.setCanChooseDirectories_(False)
        panel.setAllowsMultipleSelection_(False)
        if panel.runModal() == NSModalResponseOK:
            try:
                with open(panel.URLs()[0].path(), encoding="utf-8") as f:
                    self.vista_in.setString_(f.read())
                self._ricalcola()
            except (OSError, UnicodeDecodeError):
                pass

    def salva_(self, sender):
        panel = NSSavePanel.savePanel()
        panel.setNameFieldStringValue_("testo-giustificato.txt")
        if panel.runModal() == NSModalResponseOK:
            try:
                with open(panel.URL().path(), "w", encoding="utf-8") as f:
                    f.write(str(self.vista_out.string() or ""))
            except OSError:
                pass


def main():
    app = NSApplication.sharedApplication()
    app.setActivationPolicy_(NSApplicationActivationPolicyRegular)
    delegate = AppDelegate.alloc().init()
    app.setDelegate_(delegate)
    app.run()


if __name__ == "__main__":
    main()
