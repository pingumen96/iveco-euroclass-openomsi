"""One table for every rocker switch of the dashboard: model, textures, model.cfg and scripts all read it.
name: (pictogram, mouse event, state variable, LED variable)"""
ROCK = {
    # left column, beside the instruments
    'batteria': ('batteria', 'cp_batterietrennschalter_toggle', 'elec_busbar_main_sw', 'elec_busbar_main'),
    'posizione': ('posizione', 'kw_standlicht_toggle', 'lights_stand', 'lights_pos_on'),
    'fari': ('anabb', 'kw_scheinwerfer_toggle', 'lights_abbl', 'lights_abbl_on'),
    'nebbia': ('nebbia', 'Retronebbia', 'lights_nebbia', 'lights_nebbia_on'),
    'luce_aut': ('luce_aut', 'cp_fahrerlicht_toggle', 'lights_aut', 'lights_aut_on'),
    'specchi': ('specchi', 'Specchi_riscaldati', 'ec_specchi', 'ec_specchi_on'),
    'provaspie': ('provaspie', 'Prova_spie', 'ec_provaspie', 'ec_provaspie'),
    'display': ('display', 'Indicatori_di_linea', 'ec_display', 'ec_display_acceso'),
    # column between instruments and console
    'rallent': ('rallent', 'ec_retarder_toggle', 'ec_retarder_sw', 'tasto_rall'),
    'hazard': ('hazard', 'blinker_warn_toggle', 'lights_sw_warnblinker', 'lights_warn'),
    'gradini': ('gradini', 'Luce_gradini', 'lights_gradini', 'lights_gradini_on'),
    'freno_ferm': ('freno_ferm', 'bus_20h-switch', 'bremse_halte_sw', 'tasto_halte'),
    # console
    'clima': ('clima', 'Aria_condizionata', 'ec_clima', 'ec_clima_on'),
    'riscald': ('riscald', 'Riscaldamento', 'ec_riscald', 'ec_riscald_on'),
    'botole': ('botola', 'Botole', 'ec_botole', 'ec_botole_on'),
    'avviso': ('avviso', 'Annuncio_fermata', 'ec_annuncio', 'ec_annuncio'),
    'salone': ('salone', 'cp_licht_unterdeck_toggle', 'lights_int', 'lights_int_on'),
    'notte': ('notte', 'Luci_notturne', 'lights_notte', 'lights_notte_on'),
    'tendina': ('tendina', 'Tendina_parasole', 'ec_tendina', 'ec_tendina_on'),
    'finestrino': ('finestrino', 'Finestrino_autista', 'ec_finestrino', 'ec_finestrino_on'),
}
RN = list(ROCK)
MOM = ('provaspie', 'avviso')                                             # spring back when released
# warning lamps, 8 x 4 pictures: name -> (pictogram, colour)
V, B_, R_, G_ = (70, 240, 90), (90, 170, 255), (255, 60, 40), (255, 176, 40)
SPIE = {'fr_sx': ('freccia_sx', V), 'fr_dx': ('freccia_dx', V), 'abbagl': ('abbagl', B_), 'anabb': ('anabb', V), 'posiz': ('posizione', V), 'nebbia': ('nebbia', G_), 'retro': ('retro', G_), 'preris': ('preris', G_),
        'freno': ('freno', R_), 'freno_f': ('freno_ferm', G_), 'stop': ('stop', R_), 'aria': ('aria', R_), 'olio': ('olio', R_), 'batteria': ('batteria', R_), 'acqua': ('acqua', R_), 'riserva': ('carburante', G_),
        'porta1': ('porta1', R_), 'porta2': ('porta2', R_), 'fermata': ('fermata', G_), 'rallent': ('rallent', G_), 'abs': ('abs', G_), 'cambio': ('cambio', G_), 'botole': ('botola', G_), 'emerg': ('emergenza', R_)}
# round buttons and keys, 8 x 4 tiles
TONDI = ['porta1', 'porta2', 'D', 'N', 'R', 'fungo', 'manopola', 'pomello', '1', '2', '3', 'LINEA', '4', '5', '6', 'PERC.', '7', '8', '9', 'DEST.', 'C', '0', 'OK', 'FERM.', 'orologio', 'az', 'temp', 'ventola', 'ok_verde', 'vuoto', 'vuoto', 'vuoto']
