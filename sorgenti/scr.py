"""EuroClass scripts (own code). RAMP(v,target,rate) and friends are expanded here."""
import sys, os, re
BUS = sys.argv[1]; S = BUS + '/Script'; os.makedirs(S, exist_ok=True)
def ramp(m): v, t, r = m.groups(); return f'(L.L.{v}) {t} (L.L.{v}) - (L.S.Timegap) {r} * min (L.S.Timegap) {r} * /-/ max + (S.L.{v})'
def lag(m): v, t, r = m.groups(); return f'(L.L.{v}) {t} (L.L.{v}) - (L.S.Timegap) {r} * 1 min * + (S.L.{v})'
def w(n, t):
    t = re.sub(r'RAMP<(\w+)\|(.+?)\|([\d.]+)>', ramp, t); t = re.sub(r'LAG<(\w+)\|(.+?)\|([\d.]+)>', lag, t)
    open(f'{S}/{n}', 'w', encoding='cp1252', newline='\r\n').write(t.lstrip('\n')); return t
from comandi import *
ALL = ''
ALL += w('ec_main.osc', '''
'Iveco 380 EuroClass - script principale
{init}
	(M.L.ec_elec_init)
	(M.L.ec_motore_init)
	(M.L.ec_avm_init)
	(M.L.ec_comandi_init)
	(L.S.Weather_Temperature) 12 max 24 min (S.L.Cabinair_Temp)
	0.45 (S.L.Cabinair_relHum)
	0.008 (S.L.Cabinair_absHum)
	-1 (S.L.Spot_Select)
{end}

{macro:ec_comune}
	(M.L.ec_numero_frame)
	(M.L.ec_elec_frame)
	(M.L.ec_motore_frame)
	(M.L.ec_freni_frame)
	(M.L.ec_cambio_frame)
	(M.L.ec_porte_frame)
	(M.L.ec_luci_frame)
	(M.L.ec_pioggia_frame)
	(M.L.ec_comandi_frame)
	(M.L.ec_cabina_frame)
	(M.L.ec_avm_frame)
{end}

{frame}
	(M.L.ec_comune)
{end}

'Bus guidati dal computer
{frame_ai}
	1 (S.L.elec_busbar_main_sw)
	0 (S.L.bremse_feststell)
	9 (S.L.ec_aria)
	1 (S.L.ec_retarder_sw)
	2 (S.L.antrieb_getr_gangwahl)
	1 (S.L.ec_assist)
	(L.L.AI_Engine) 0 > (S.L.engine_on) (S.L.engine_injection_on)
	(L.L.AI_Light) 0 > (S.L.lights_stand) (S.L.lights_abbl)
	(L.L.AI_Interiorlight) 0 > (S.L.lights_int)
	(L.L.PrecipRate) 0 > 2 * (S.L.wiper_mode)
	0 (S.L.lights_sw_blinker)
	(L.L.AI_Blinker_L) 0 >
	{if}
		-1 (S.L.lights_sw_blinker)
	{endif}
	(L.L.AI_Blinker_R) 0 >
	{if}
		1 (S.L.lights_sw_blinker)
	{endif}
	(L.L.AI_Scheduled_AtStation) s0
	1 =
	{if}
		(L.L.Velocity) abs 1 <
		{if}
			1 (S.L.doorTarget_0) (S.L.bremse_halte_sw)
			(L.L.PAX_Exit0_Req) 0 >
			{if}
				1 (S.L.doorTarget_1)
			{endif}
		{endif}
	{endif}
	(L.L.AI_Scheduled_AtStation) 0 <
	{if}
		0 (S.L.doorTarget_0) (S.L.doorTarget_1)
		(L.L.door_0) (L.L.door_1) + 0.01 <
		{if}
			0 (S.L.bremse_halte_sw)
			0 (S.L.AI_Scheduled_AtStation)
		{endif}
	{endif}
	(M.L.ec_comune)
{end}
''')
ALL += w('ec_motore.osc', '''
'Impianto elettrico e motore
{macro:ec_elec_init}
	0 (S.L.elec_busbar_main_sw) (S.L.elec_busbar_main)
{end}
{trigger:cp_batterietrennschalter_toggle}
	(L.L.elec_busbar_main_sw) ! (S.L.elec_busbar_main_sw)
	(T.L.ev_interruttore)
{end}
{macro:ec_numero_frame}
	' ec_num_pos (place and colour) and ec_num_tipo (how it is written) are set by the livery
	(L.L.ec_num_pos) (S.L.ec_num_pos)
	' the livery also says whether the engine lid has the long slot
	(L.L.ec_feritoia_via) (S.L.ec_feritoia_via)
	(L.$.number) (S.$.ec_num_t)
	(L.L.ec_num_tipo) 1 =
	{if}
		' ARST 0601-0640
		"06" (L.$.number) 1 $cutBegin $+ (S.$.ec_num_t)
	{endif}
	(L.L.ec_num_tipo) 2 =
	{if}
		' Ferrovie Meridionali Sarde 750-769, the twenty coaches bought in 1996-97
		(L.$.number) $StrToFloat 101 - 20 % 750 + $IntToStr (S.$.ec_num_t)
	{endif}
	(L.L.ec_num_tipo) 3 =
	{if}
		' Cotral 5101-5140
		"51" (L.$.number) 1 $cutBegin $+ (S.$.ec_num_t)
	{endif}
	(L.L.ec_num_tipo) 4 =
	{if}
		' SITA 4001-4040
		"40" (L.$.number) 1 $cutBegin $+ (S.$.ec_num_t)
	{endif}
	(L.L.ec_num_tipo) 5 =
	{if}
		' Trentino 1601-1640
		"16" (L.$.number) 1 $cutBegin $+ (S.$.ec_num_t)
	{endif}
	(L.L.ec_num_tipo) 6 =
	{if}
		' ATL K5001-K5040
		"K50" (L.$.number) 1 $cutBegin $+ (S.$.ec_num_t)
	{endif}
	(L.L.ec_num_tipo) 7 =
	{if}
		' ARPA 1001-1040
		"10" (L.$.number) 1 $cutBegin $+ (S.$.ec_num_t)
	{endif}
{end}

{macro:ec_elec_frame}
	(L.L.elec_busbar_main_sw) (S.L.elec_busbar_main)
{end}

{macro:ec_motore_init}
	0 (S.L.engine_on) (S.L.engine_n) (S.L.engine_starter)
	1 (S.L.engine_injection_on)
	1 (S.L.antrieb_getr_gangwahl) (S.L.ec_marcia)
	2 (S.L.ec_presel) (S.L.ec_consiglio)
	1 (S.L.ec_innesto)
	0 (S.L.ec_assist)
	9 (S.L.ec_cambiata_t)
	1 (S.L.bremse_feststell) (S.L.ec_retarder_sw)
	0 (S.L.bremse_halte_sw)
	(L.S.Weather_Temperature) 20 max (S.L.engine_temperature)
	100 150 random + (S.L.engine_tank_content)
	20 random 10 / 7.6 + (S.L.ec_aria)
{end}

{trigger:kw_m_enginestart}
	(M.L.ec_avvia)
{end}
{macro:ec_avvia}
	(L.L.elec_busbar_main) (L.L.ec_emergenza_t) ! &&
	{if}
		(L.L.engine_on) !
		{if}
			(L.L.antrieb_getr_gangwahl) 1 =
			{if}
				1 (S.L.engine_starter) (S.L.engine_injection_on)
				0 (S.L.ec_avviam_t)
				(T.L.ev_interruttore)
			{else}
				1 (S.L.ec_msg)
				3 (S.L.ec_msg_t)
			{endif}
		{else}
			(L.L.Velocity) abs 5 < (L.L.engine_starter) ! &&
			{if}
				0 (S.L.engine_injection_on)
				(T.L.ev_interruttore)
			{endif}
		{endif}
	{endif}
{end}
{trigger:kw_m_enginestart_off}
	0 (S.L.engine_starter)
{end}
{trigger:kw_m_engineshutdown}
	0 (S.L.engine_injection_on)
{end}

{macro:ec_motore_frame}
	(L.L.engine_starter) (L.L.engine_on) ! && (L.L.elec_busbar_main) &&
	{if}
		(L.L.ec_avviam_t) (L.S.Timegap) + (S.L.ec_avviam_t)
		LAG<engine_n|190|5>
		(L.L.ec_avviam_t) 0.85 >
		{if}
			1 (S.L.engine_on)
			380 (S.L.engine_n)
			(T.L.ev_accensione)
		{endif}
		1 (S.L.ec_motorino)
	{else}
		0 (S.L.ec_motorino)
	{endif}
	(L.L.engine_on) (L.L.engine_injection_on) ! && (L.L.elec_busbar_main) ! (L.L.engine_on) && ||
	{if}
		0 (S.L.engine_on)
		(T.L.ev_spegnimento)
	{endif}
	(L.L.engine_on) ! (L.L.engine_starter) ! &&
	{if}
		RAMP<engine_n|0|520>
	{endif}
	'acceleratore elettronico: escluso a porte aperte o con freno di fermata
	(L.L.Throttle) (L.L.engine_on) * (S.L.engine_internal_throttle)
	(L.L.bremse_halte)
	{if}
		0 (S.L.engine_internal_throttle)
	{endif}
	'limitatore a 100 km/h
	(L.L.engine_internal_throttle) 101 (L.L.Velocity) - 4 / 0 max 1 min min (S.L.engine_internal_throttle)
	RAMP<engine_throttle_injection|(L.L.engine_internal_throttle)|1.5>
	'temperatura, gasolio
	(L.L.engine_on)
	{if}
		RAMP<engine_temperature|84 (L.L.engine_throttle_injection) 5 * +|0.35>
		(L.L.engine_tank_content) (L.S.Timegap) (L.L.engine_n) * 0.0000009 (L.L.engine_throttle_injection) 0.000007 * + * - 5 max (S.L.engine_tank_content)
	{else}
		RAMP<engine_temperature|(L.S.Weather_Temperature)|0.01>
	{endif}
	(L.L.engine_tank_content) 300 / (S.L.tank_percent)
	(L.L.engine_on) (L.L.engine_throttle_injection) 14 * 2 + * (S.L.ec_fumo)
	'grandezze per i suoni: giri con le piccole oscillazioni vere, carico ammorbidito, giri al secondo della turbina
	(L.L.ec_osc_t) (L.S.Timegap) + (S.L.ec_osc_t)
	0.4 >
	{if}
		0 (S.L.ec_osc_t)
		200 random 100 - 100 / (S.L.ec_osc_b)
	{endif}
	LAG<ec_osc|(L.L.ec_osc_b)|2.5>
	(L.L.engine_n) (L.L.ec_osc) 0.0045 * (L.L.engine_on) * 1 + * (S.L.ec_giri_s)
	LAG<ec_carico_s|(L.L.ec_carico)|8>
	(L.L.engine_n) 560 - 1600 / 0 max 1.1 min (L.L.ec_carico_s) 0.6 * 0.4 + * 1400 * 550 (L.L.engine_n) * 560 / 550 min + s4
	(L.L.ec_turbo) l4 >
	{if}
		RAMP<ec_turbo|l4|450>
	{else}
		LAG<ec_turbo|l4|3.2>
	{endif}
{end}
{trigger:veh_tank}
	(L.L.engine_tank_content) (L.S.Timegap) 6 * + 300 min (S.L.engine_tank_content)
{end}
''')
ALL += w('ec_cambio.osc', '''
'Cambio automatico a 5 marce con convertitore e rallentatore
{trigger:automatic_R}
	1 (S.L.pt_gear_R)
	(L.L.Velocity) abs 4 <
	{if}
		0 (S.L.antrieb_getr_gangwahl)
		1 (S.L.ec_marcia)
	{endif}
	(T.L.ev_tasto)
{end}
{trigger:automatic_N}
	1 (S.L.pt_gear_N)
	1 (S.L.antrieb_getr_gangwahl)
	(T.L.ev_tasto)
{end}
{trigger:automatic_D}
	1 (S.L.pt_gear_D)
	(L.L.Velocity) -4 >
	{if}
		2 (S.L.antrieb_getr_gangwahl)
	{endif}
	(T.L.ev_tasto)
{end}
{trigger:automatic_1}
	(M.L.ec_sel_D)
{end}
{trigger:automatic_2}
	(M.L.ec_sel_D)
{end}
{macro:ec_sel_D}
	(L.L.Velocity) -4 >
	{if}
		2 (S.L.antrieb_getr_gangwahl)
	{endif}
	(T.L.ev_tasto)
{end}
{trigger:ec_retarder_toggle}
	(L.L.ec_retarder_sw) ! (S.L.ec_retarder_sw)
	(T.L.ev_tasto)
{end}

{macro:ec_cambio_frame}
	(L.L.antrieb_getr_gangwahl) (S.L.antrieb_getr_gangvorwahl)
	(L.L.n_Wheel) abs (C.L.ec_ponte) * (S.L.ec_n_albero)
	(L.L.ec_n_albero) (L.L.ec_marcia) (F.L.ec_rapporti) * (S.L.ec_n_ing)
	(L.L.ec_cambiata_t) (L.S.Timegap) + (S.L.ec_cambiata_t)

	'--- scelta della marcia
	(L.L.antrieb_getr_gangwahl) 2 = (L.L.ec_cambiata_t) 0.9 > &&
	{if}
		(L.L.ec_n_ing) 1350 (L.L.engine_throttle_injection) 720 * + > (L.L.ec_marcia) 5 < &&
		{if}
			(L.L.ec_marcia) 1 + (S.L.ec_marcia)
			0 (S.L.ec_cambiata_t)
		{else}
			(L.L.ec_n_ing) 720 (L.L.engine_throttle_injection) 270 * + (L.L.ec_retarder) 180 * + < (L.L.ec_marcia) 1 > &&
			{if}
				(L.L.ec_marcia) 1 - (S.L.ec_marcia)
				0.35 (S.L.ec_cambiata_t)
			{endif}
		{endif}
	{endif}
	(L.L.ec_n_albero) (L.L.ec_marcia) (F.L.ec_rapporti) * (S.L.ec_n_ing)
	(L.L.antrieb_getr_gangwahl) 1 =
	{if}
		0 (S.L.antrieb_getr_aktugang)
	{else}
		(L.L.ec_marcia) (S.L.antrieb_getr_aktugang)
	{endif}

	(L.L.engine_on)
	{if}
		(L.L.antrieb_getr_gangwahl) 1 =
		{if}
			'--- folle
			LAG<engine_n|580 (L.L.engine_throttle_injection) 1450 * +|3.5>
			0 (S.L.M_Wheel) (S.L.ec_coppia)
		{else}
			'--- convertitore: slitta in partenza, poi si blocca
			(L.L.ec_n_ing) 650 - 400 / 0 max 1 min (S.L.ec_blocco)
			580 (L.L.engine_throttle_injection) 1080 * + 1 (L.L.ec_blocco) - * (L.L.ec_n_ing) (L.L.ec_blocco) * + 560 max s0
			LAG<engine_n|l0|5>
			'coppia motore
			(L.L.engine_n) (F.L.ec_coppia_max) (L.L.engine_throttle_injection) * (S.L.ec_coppia)
			'moltiplicazione del convertitore
			(L.L.ec_coppia) 1 0.85 1 (L.L.ec_n_ing) 1100 / - 0 max * + * (S.L.ec_coppia)
			'trascinamento al minimo
			(L.L.ec_n_ing) 420 < (L.L.Brake) 0.05 < && (L.L.engine_throttle_injection) 0.05 < && (L.L.bremse_halte) ! && (L.L.bremse_feststell) ! &&
			{if}
				(L.L.ec_coppia) 75 1 (L.L.ec_n_ing) 420 / - * + (S.L.ec_coppia)
			{endif}
			'freno motore
			(L.L.ec_coppia) 1 (L.L.engine_throttle_injection) 6 * 1 min - 50 (L.L.engine_n) 0.055 * + * (L.L.ec_blocco) * - (S.L.ec_coppia)
			'durante la cambiata la coppia cala
			(L.L.ec_cambiata_t) 0.45 <
			{if}
				(L.L.ec_coppia) 0.35 * (S.L.ec_coppia)
			{endif}
			(L.L.antrieb_getr_gangwahl) 0 =
			{if}
				(L.L.ec_coppia) (C.L.ec_rapporto_retro) * (C.L.ec_ponte) * 0.87 * (C.L.ec_coppia_ruota) min /-/ (S.L.M_Wheel)
				(L.L.n_Wheel) -70 <
				{if}
					0 (S.L.M_Wheel)
				{endif}
			{else}
				(L.L.ec_coppia) (L.L.ec_marcia) (F.L.ec_rapporti) * (C.L.ec_ponte) * 0.87 * (C.L.ec_coppia_ruota) min (S.L.M_Wheel)
			{endif}
		{endif}
	{else}
		0 (S.L.M_Wheel) (S.L.ec_coppia)
	{endif}
	(L.L.engine_throttle_injection) (L.L.engine_on) * (S.L.ec_carico)

	'--- rallentatore idraulico: prima corsa del pedale del freno
	(L.L.ec_retarder_sw) (L.L.Brake) 0.02 > (L.L.leva_rallent_t) 0 > (L.L.Throttle) 0.05 < && || && (L.L.antrieb_getr_gangwahl) 1 > && (L.L.n_Wheel) 45 > && (L.L.engine_on) &&
	{if}
		RAMP<ec_retarder|(L.L.Brake) 2.4 * 1 min (L.L.leva_rallent_t) 4 / max (L.L.n_Wheel) 45 - 70 / 1 min *|2.5>
	{else}
		RAMP<ec_retarder|0|3>
	{endif}
	(L.L.M_Wheel) (L.L.ec_retarder) (C.L.ec_retarder_coppia) * - (S.L.M_Wheel)
	'resistenza dell''aria (cresce col quadrato della velocita)
	(L.L.M_Wheel) (L.L.Velocity) d abs * 0.115 * - (S.L.M_Wheel)
{end}
''')

ALL += w('ec_cambio_avs.osc', '''
'Cambio ZF 8S 180 a 8 marce con comando elettropneumatico AVS (sequenziale)
'ec_assist 1: esegue da solo la marcia consigliata; 0: comanda la leva. Col pedale frizione entra la marcia consigliata
{trigger:kw_s_plus}
	(M.L.ec_avs_piu)
{end}
{macro:ec_avs_piu}
	1 (S.L.ec_leva)
	(T.L.ev_leva)
	0 (S.L.ec_assist)
	(L.L.antrieb_getr_gangwahl) 2 =
	{if}
		(L.L.ec_presel) 8 <
		{if}
			(L.L.ec_presel) 1 + (S.L.ec_presel)
		{endif}
	{else}
		(L.L.antrieb_getr_gangwahl) 1 =
		{if}
			2 (S.L.antrieb_getr_gangwahl)
			(L.L.ec_consiglio) 2 max (S.L.ec_presel)
		{else}
			1 (S.L.antrieb_getr_gangwahl)
		{endif}
	{endif}
{end}
{trigger:kw_s_minus}
	(M.L.ec_avs_meno)
{end}
{macro:ec_avs_meno}
	-1 (S.L.ec_leva)
	(T.L.ev_leva)
	0 (S.L.ec_assist)
	(L.L.antrieb_getr_gangwahl) 2 =
	{if}
		(L.L.ec_presel) 1 > (L.L.Velocity) abs 3 > &&
		{if}
			'niente scalata che porterebbe il motore fuori giri
			(L.L.ec_n_albero) (L.L.ec_presel) 1 - (F.L.ec_rapporti) * 2250 <
			{if}
				(L.L.ec_presel) 1 - (S.L.ec_presel)
			{endif}
		{else}
			(L.L.Velocity) abs 3 > !
			{if}
				1 (S.L.antrieb_getr_gangwahl)
			{endif}
		{endif}
	{else}
		(L.L.antrieb_getr_gangwahl) 1 = (L.L.Velocity) abs 3 < &&
		{if}
			0 (S.L.antrieb_getr_gangwahl)
		{endif}
	{endif}
{end}
{trigger:automatic_D}
	1 (S.L.pt_gear_D)
	(L.L.Velocity) -4 >
	{if}
		2 (S.L.antrieb_getr_gangwahl)
		1 (S.L.ec_assist)
		(L.L.ec_consiglio) 1 max (S.L.ec_presel)
	{endif}
	(T.L.ev_tasto)
{end}
{trigger:automatic_N}
	1 (S.L.pt_gear_N)
	1 (S.L.antrieb_getr_gangwahl)
	(T.L.ev_tasto)
{end}
{trigger:automatic_R}
	1 (S.L.pt_gear_R)
	(L.L.Velocity) abs 4 <
	{if}
		0 (S.L.antrieb_getr_gangwahl)
	{endif}
	(T.L.ev_tasto)
{end}
{trigger:ec_retarder_toggle}
	(L.L.ec_retarder_sw) ! (S.L.ec_retarder_sw)
	(T.L.ev_tasto)
{end}

'col mouse: un clic o una spinta in avanti sale, tirando indietro scala
{trigger:Leva_AVS}
	0 (S.L.ec_trascina) (S.L.ec_mosso)
{end}
{trigger:Leva_AVS_drag}
	(L.L.ec_trascina) (L.S.mouse_y) + (S.L.ec_trascina)
	(L.L.ec_mosso) !
	{if}
		(L.L.ec_trascina) -18 <
		{if}
			1 (S.L.ec_mosso)
			(M.L.ec_avs_piu)
		{endif}
		(L.L.ec_trascina) 18 >
		{if}
			1 (S.L.ec_mosso)
			(M.L.ec_avs_meno)
		{endif}
	{endif}
{end}
{trigger:Leva_AVS_off}
	(L.L.ec_mosso) !
	{if}
		(M.L.ec_avs_piu)
	{endif}
{end}

{macro:ec_cambio_frame}
	RAMP<ec_leva|0|5>
	(L.L.ec_leva) (S.L.leva_cambio_pos)
	(L.L.ec_marcia) 1 max 8 min (S.L.ec_marcia)
	(L.L.ec_presel) 1 max 8 min (S.L.ec_presel)
	(L.L.antrieb_getr_gangwahl) (S.L.antrieb_getr_gangvorwahl)
	(L.L.n_Wheel) abs (C.L.ec_ponte) * (S.L.ec_n_albero)
	(L.L.ec_n_albero) (L.L.ec_marcia) (F.L.ec_rapporti) * (S.L.ec_n_ing)
	(L.L.ec_cambiata_t) (L.S.Timegap) + 60 min (S.L.ec_cambiata_t)

	'--- marcia consigliata dalla centralina
	(L.L.ec_marcia) (S.L.ec_consiglio)
	(L.L.Velocity) abs 4 <
	{if}
		2 (S.L.ec_consiglio)
	{else}
		(L.L.ec_n_ing) 1380 (L.L.engine_throttle_injection) 420 * + >
		{if}
			(L.L.ec_marcia) 1 + 8 min (S.L.ec_consiglio)
			(L.L.ec_marcia) 7 < (L.L.ec_n_albero) (L.L.ec_marcia) 2 + (F.L.ec_rapporti) * 830 (L.L.engine_throttle_injection) 0.5 - 0 max 440 * (L.L.ec_marcia) 3 > * + > &&
			{if}
				(L.L.ec_marcia) 2 + (S.L.ec_consiglio)
			{endif}
		{else}
			(L.L.ec_n_ing) 800 (L.L.engine_throttle_injection) 130 * + <
			{if}
				(L.L.ec_marcia) 1 - 2 max (L.L.ec_marcia) min (S.L.ec_consiglio)
				(L.L.ec_marcia) 3 > (L.L.ec_n_albero) (L.L.ec_marcia) 2 - (F.L.ec_rapporti) * 1150 < &&
				{if}
					(L.L.ec_marcia) 2 - (S.L.ec_consiglio)
				{endif}
			{endif}
		{endif}
	{endif}
	(L.L.ec_assist) (L.L.ec_cambiata_t) 2 > && (L.L.antrieb_getr_gangwahl) 2 = &&
	{if}
		'in frenata si scala solo a giri bassi
		(L.L.ec_consiglio) (L.L.ec_marcia) >= (L.L.Brake) 0.05 < || (L.L.ec_n_ing) 700 < ||
		{if}
			(L.L.ec_consiglio) (S.L.ec_presel)
		{endif}
	{endif}
	'fermi col freno premuto in una marcia alta: si torna a quella di partenza
	(L.L.antrieb_getr_gangwahl) 2 = (L.L.Velocity) abs 1 < && (L.L.Brake) 0.02 > && (L.L.ec_presel) 3 > &&
	{if}
		2 (S.L.ec_presel)
	{endif}
	'pedale della frizione: entra la marcia consigliata
	(L.L.Clutch) 0.8 > (L.L.ec_friz_prec) 0.8 > ! && (L.L.antrieb_getr_gangwahl) 2 = && (L.L.ec_presel) (L.L.ec_marcia) = &&
	{if}
		(L.L.ec_consiglio) (S.L.ec_presel)
	{endif}
	(L.L.Clutch) (S.L.ec_friz_prec)

	'--- esecuzione: frizione aperta, innesto, frizione chiusa
	(L.L.ec_presel) (L.L.ec_marcia) = ! (L.L.antrieb_getr_gangwahl) 2 = && (L.L.ec_cambiata_t) 1.8 > &&
	{if}
		(L.L.Velocity) abs 2 <
		{if}
			(L.L.ec_presel) (S.L.ec_marcia)
		{else}
			0 (S.L.ec_cambiata_t)
			3 random s6
			l6 0 =
			{if}
				(T.L.ev_cambiata_0)
			{else}
				l6 1 =
				{if}
					(T.L.ev_cambiata_1)
				{else}
					(T.L.ev_cambiata_2)
				{endif}
			{endif}
		{endif}
	{endif}
	(L.L.ec_cambiata_t) 0.7 > (L.L.ec_cambiata_t) 1.2 < &&
	{if}
		(L.L.ec_presel) (S.L.ec_marcia)
	{endif}
	(L.L.ec_cambiata_t) 1.2 <
	{if}
		RAMP<ec_innesto|0|5>
	{else}
		RAMP<ec_innesto|1|1.9>
	{endif}
	(L.L.ec_innesto) 1 (L.L.Clutch) - min (S.L.ec_innesto)
	(L.L.ec_n_albero) (L.L.ec_marcia) (F.L.ec_rapporti) * (S.L.ec_n_ing)
	(L.L.antrieb_getr_gangwahl) 0 =
	{if}
		(L.L.ec_n_albero) (C.L.ec_rapporto_retro) * (S.L.ec_n_ing)
	{endif}
	(L.L.antrieb_getr_gangwahl) 1 =
	{if}
		0 (S.L.antrieb_getr_aktugang)
	{else}
		(L.L.ec_marcia) (S.L.antrieb_getr_aktugang)
	{endif}

	(L.L.engine_on)
	{if}
		(L.L.antrieb_getr_gangwahl) 1 =
		{if}
			LAG<engine_n|600 (L.L.engine_throttle_injection) 1600 * +|3>
			0 (S.L.M_Wheel) (S.L.ec_coppia)
		{else}
			'quota di frizione che prende: slitta in partenza, si apre prima di spegnere il motore
			(L.L.ec_n_ing) 520 - 160 / 0 max 1 min (S.L.ec_blocco)
			(L.L.ec_blocco) (L.L.engine_throttle_injection) 2.2 * 1 min max (L.L.ec_innesto) * s1
			(L.L.ec_cambiata_t) 1.2 <
			{if}
				'durante la cambiata il motore si porta ai giri della marcia nuova
				(L.L.ec_n_albero) (L.L.ec_presel) (F.L.ec_rapporti) * 600 max 2300 min s0
				LAG<engine_n|l0|2>
				0 (S.L.ec_coppia)
			{else}
				600 (L.L.engine_throttle_injection) 620 * + 1 (L.L.ec_blocco) - * (L.L.ec_n_ing) (L.L.ec_blocco) * + 600 max s0
				'partenza: la frizione slitta finche' l'albero non raggiunge il motore, senza cali di giri
				(L.L.ec_marcia) 4 < (L.L.ec_n_ing) 1100 < &&
				{if}
					620 (L.L.ec_n_ing) 0.42 * 170 + (L.L.engine_throttle_injection) 2.2 * 1 min * + (L.L.ec_n_ing) max s0
				{endif}
				(L.L.ec_innesto) 0.3 < (L.L.ec_cambiata_t) 1.8 > &&
				{if}
					600 (L.L.engine_throttle_injection) 1500 * + s0
				{endif}
				LAG<engine_n|l0|7>
				(L.L.engine_n) (F.L.ec_coppia_max) (L.L.engine_throttle_injection) * l1 * (S.L.ec_coppia)
				'limitatore nelle marce basse: spunto da autobus, senza strappi
				(L.L.ec_coppia) (C.L.ec_coppia_ruota) (L.L.ec_marcia) (F.L.ec_rapporti) (C.L.ec_ponte) * / min (S.L.ec_coppia)
				'freno motore
				(L.L.ec_coppia) 1 (L.L.engine_throttle_injection) 6 * 1 min - 60 (L.L.engine_n) 0.075 * + * (L.L.ec_blocco) * (L.L.ec_innesto) * - (S.L.ec_coppia)
			{endif}
			(L.L.antrieb_getr_gangwahl) 0 =
			{if}
				(L.L.ec_coppia) (C.L.ec_rapporto_retro) * (C.L.ec_ponte) * 0.92 * /-/ (S.L.M_Wheel)
			{else}
				(L.L.ec_coppia) (L.L.ec_marcia) (F.L.ec_rapporti) * (C.L.ec_ponte) * 0.92 * (S.L.M_Wheel)
			{endif}
		{endif}
	{else}
		0 (S.L.M_Wheel) (S.L.ec_coppia)
	{endif}
	(L.L.engine_throttle_injection) (L.L.engine_on) * (L.L.ec_cambiata_t) 1.3 > * (S.L.ec_carico)

	'--- rallentatore: prima corsa del pedale del freno
	(L.L.ec_retarder_sw) (L.L.Brake) 0.02 > (L.L.leva_rallent_t) 0 > (L.L.Throttle) 0.05 < && || && (L.L.antrieb_getr_gangwahl) 1 > && (L.L.n_Wheel) 45 > && (L.L.engine_on) &&
	{if}
		RAMP<ec_retarder|(L.L.Brake) 2.4 * 1 min (L.L.leva_rallent_t) 4 / max (L.L.n_Wheel) 45 - 70 / 1 min *|2.5>
	{else}
		RAMP<ec_retarder|0|3>
	{endif}
	(L.L.M_Wheel) (L.L.ec_retarder) (C.L.ec_retarder_coppia) * - (S.L.M_Wheel)
	(L.L.M_Wheel) (L.L.Velocity) d abs * 0.115 * - (S.L.M_Wheel)
{end}
''')
ALL += w('ec_freni.osc', '''
'Freni ad aria, freno a mano, freno di fermata
{trigger:parking_brake_toggle}
	(L.L.bremse_feststell) ! (S.L.bremse_feststell)
	{if}
		(T.L.ev_freno_mano_ins)
	{else}
		(T.L.ev_freno_mano_dis)
	{endif}
{end}
{trigger:bus_20h-switch}
	(L.L.bremse_halte_sw) ! (S.L.bremse_halte_sw)
	(T.L.ev_tasto)
{end}
{macro:ec_freni_frame}
	'aria compressa (bar)
	(L.L.engine_on)
	{if}
		(L.L.ec_aria) 8.2 <
		{if}
			1 (S.L.ec_compressore)
		{endif}
		(L.L.ec_compressore)
		{if}
			(L.L.ec_aria) (L.S.Timegap) (L.L.engine_n) * 0.00012 * + (S.L.ec_aria)
			10.4 >
			{if}
				0 (S.L.ec_compressore)
				(T.L.ev_scarico_aria)
			{endif}
		{endif}
	{endif}
	'pedale
	(L.L.bremse_p) s1
	RAMP<bremse_p|(L.L.Brake) (L.L.ec_aria) 6 / 1 min *|4>
	(L.L.bremse_p) l1 >
	{if}
		(L.L.ec_aria) (L.L.bremse_p) l1 - 0.22 * - 0 max (S.L.ec_aria)
	{endif}
	(L.L.bremse_p) l1 < (L.L.ec_sfiato) ! && l1 0.25 > && (L.L.Brake) 0.05 < &&
	{if}
		1 (S.L.ec_sfiato)
		3 random s6
		l6 0 =
		{if}
			(T.L.ev_freno_rilascio_0)
		{else}
			l6 1 =
			{if}
				(T.L.ev_freno_rilascio_1)
			{else}
				(T.L.ev_freno_rilascio_2)
			{endif}
		{endif}
	{endif}
	(L.L.Brake) 0.1 >
	{if}
		0 (S.L.ec_sfiato)
	{endif}
	'fischio dei dischi negli ultimi metri: deciso a ogni frenata (circa una su due), tono diverso ogni volta
	(L.L.Velocity) abs s2
	l2 15 > (L.L.bremse_p) 0.05 < &&
	{if}
		100 random 50 < (S.L.ec_fischia)
		100 random 0.0016 * 0.92 + (S.L.ec_fischio_f)
	{endif}
	l2 11 < l2 0.4 > && (L.L.bremse_p) 0.06 > && (L.L.ec_fischia) && s3
	11 l2 - 4 / 1 min l2 0.4 - 1.6 / 1 min min (L.L.bremse_p) 0.06 - 4 * 1 min * l3 * 0 max s5
	RAMP<ec_fischio_v|l5|3>
	l2 0.005 * 0.975 + (L.L.ec_fischio_f) * (S.L.ec_fischio_p)
	'freno di fermata: pulsante oppure porte aperte
	(L.L.bremse_halte_sw) (L.L.door_0) (L.L.door_1) + 0.02 > || (L.L.doorTarget_0) || (L.L.doorTarget_1) || (L.L.Velocity) abs 4 < && (L.L.elec_busbar_main) && (S.L.bremse_halte)
	'il freno a mano resta inserito sotto i 5 bar
	(L.L.bremse_feststell) (L.L.ec_aria) 5 < ||
	{if}
		RAMP<bremse_p_mano|1|3>
	{else}
		RAMP<bremse_p_mano|0|2.5>
	{endif}
	(L.L.bremse_p) (C.L.ec_freno_ant) * (S.L.Axle_Brakeforce_0_L) (S.L.Axle_Brakeforce_0_R)
	(L.L.bremse_p) (C.L.ec_freno_post) * (L.L.bremse_p_mano) (C.L.ec_freno_mano) * max (L.L.bremse_halte) 22000 * max (S.L.Axle_Brakeforce_1_L) (S.L.Axle_Brakeforce_1_R)
{end}
''')
ALL += w('ec_porte.osc', '''
'Porte rototraslanti: 0 anteriore (entrata), 1 centrale (uscita)
{trigger:bus_doorfront0}
	1 (S.L.pt_porta1)
	(M.L.ec_porta0)
{end}
{macro:ec_porta0}
	(L.L.elec_busbar_main) (L.L.Velocity) abs 5 < (L.L.doorTarget_0) || &&
	{if}
		(L.L.doorTarget_0) ! (S.L.doorTarget_0)
		{if}
			(T.L.ev_porta0_apre)
		{else}
			(T.L.ev_porta0_chiude)
		{endif}
	{endif}
{end}
{trigger:bus_dooraft}
	1 (S.L.pt_porta2)
	(M.L.ec_porta1)
{end}
{macro:ec_porta1}
	(L.L.elec_busbar_main) (L.L.Velocity) abs 5 < (L.L.doorTarget_1) || &&
	{if}
		(L.L.doorTarget_1) ! (S.L.doorTarget_1)
		{if}
			(T.L.ev_porta1_apre)
			0 (S.L.haltewunsch)
		{else}
			(T.L.ev_porta1_chiude)
		{endif}
	{endif}
{end}
{trigger:bus_doorfront0_external}
	1 (S.L.pt_est)
	(L.L.Velocity) abs 5 <
	{if}
		(L.L.doorTarget_0) ! (S.L.doorTarget_0)
		{if}
			(T.L.ev_porta0_apre)
		{else}
			(T.L.ev_porta0_chiude)
		{endif}
	{endif}
{end}
{trigger:Annuncio_fermata}
	1 (S.L.ec_annuncio)
	(M.L.ec_annuncia)
{end}
{trigger:Annuncio_fermata_off}
	0 (S.L.ec_annuncio)
{end}
{trigger:Microfono}
	1 (S.L.pt_microfono)
	(M.L.ec_annuncia)
{end}
{macro:ec_annuncia}
	(L.L.elec_busbar_main)
	{if}
		8 (S.L.ec_annuncio_t)
		(T.L.ev_gong)
	{endif}
{end}
{trigger:door_haltewunsch}
	(M.L.ec_campanello)
{end}
{macro:ec_campanello}
	(L.L.haltewunsch) ! (L.L.elec_busbar_main) && (L.L.doorTarget_1) ! &&
	{if}
		1 (S.L.haltewunsch)
		(T.L.ev_campanello)
	{endif}
{end}
{macro:ec_porte_frame}
	(L.L.PAX_Exit0_Req) 0 > (L.L.AI) ! && (L.L.Velocity) abs 8 > &&
	{if}
		(M.L.ec_campanello)
	{endif}
	RAMP<door_0|(L.L.doorTarget_0)|0.5>
	RAMP<door_1|(L.L.doorTarget_1)|0.5>
	(L.L.door_0) 5 * 1 min 0.115 * (S.L.door_0_x)
	(L.L.door_0) 0.15 - 0.85 / 0 max s0
	3 2 l0 * - l0 * l0 * (S.L.door_0_y)
	(L.L.door_1) 5 * 1 min 0.115 * (S.L.door_1_x)
	(L.L.door_1) 0.15 - 0.85 / 0 max s0
	3 2 l0 * - l0 * l0 * (S.L.door_1_y)
	(L.L.door_0) 0.9 > (S.L.PAX_Entry0_Open) (S.L.PAX_Exit1_Open)
	(L.L.door_1) 0.9 > (S.L.PAX_Exit0_Open)
	(L.L.door_0) (L.L.door_1) max (S.L.ec_porte_aperte)
{end}
''')
ALL += w('ec_luci.osc', '''
'Luci esterne, interne, frecce, tergicristalli
{trigger:kw_standlicht_toggle}
	(L.L.lights_stand) ! (S.L.lights_stand)
	(L.L.lights_stand) !
	{if}
		0 (S.L.lights_abbl) (S.L.lights_fern)
	{endif}
	(T.L.ev_interruttore)
{end}
{trigger:kw_scheinwerfer_toggle}
	(L.L.lights_abbl) ! (S.L.lights_abbl)
	{if}
		1 (S.L.lights_stand)
	{else}
		0 (S.L.lights_fern)
	{endif}
	(T.L.ev_interruttore)
{end}
{trigger:kw_fernlicht_toggle}
	(L.L.lights_fern) ! (S.L.lights_fern)
	(T.L.ev_tasto)
{end}
{trigger:cp_licht_unterdeck_toggle}
	(L.L.lights_int) ! (S.L.lights_int)
	(T.L.ev_interruttore)
{end}
{trigger:cp_fahrerlicht_toggle}
	(L.L.lights_aut) ! (S.L.lights_aut)
	(T.L.ev_interruttore)
{end}
{trigger:blinker_left_set}
	-1 (S.L.lights_sw_blinker)
	0 (S.L.ec_frecce_sterzo)
	(T.L.ev_interruttore)
{end}
{trigger:blinker_right_set}
	1 (S.L.lights_sw_blinker)
	0 (S.L.ec_frecce_sterzo)
	(T.L.ev_interruttore)
{end}
{trigger:blinker_off}
	0 (S.L.lights_sw_blinker)
	(T.L.ev_interruttore)
{end}
{trigger:blinker_warn_toggle}
	(L.L.lights_sw_warnblinker) ! (S.L.lights_sw_warnblinker)
	(T.L.ev_interruttore)
{end}
{trigger:kw_wipermode_up}
	(M.L.ec_tergi_su)
{end}
{trigger:Leva_tergicristalli}
	(M.L.ec_tergi_su)
{end}
{trigger:cp_wischer_intervall_toggle}
	(L.L.wiper_mode) 1 = ! (S.L.wiper_mode)
	(T.L.ev_interruttore)
{end}
'lavavetri: spruzza finche' il comando e' premuto, poi tre passate per asciugare
{trigger:cp_wischer_wascher_button}
	(L.L.elec_busbar_main) (S.L.wiper_wash)
{end}
{trigger:cp_wischer_wascher_button_off}
	0 (S.L.wiper_wash)
{end}
{trigger:Lavavetri}
	(L.L.elec_busbar_main) (S.L.wiper_wash)
{end}
{trigger:Lavavetri_off}
	0 (S.L.wiper_wash)
{end}
{macro:ec_tergi_su}
	(L.L.wiper_mode) 1 + s0
	3 >
	{if}
		0 s0
	{endif}
	l0 (S.L.wiper_mode)
	(T.L.ev_interruttore)
{end}
{trigger:horn}
	(L.L.elec_busbar_main) (S.L.ec_clacson)
{end}
{trigger:horn_off}
	0 (S.L.ec_clacson)
{end}

{macro:ec_luci_frame}
	(L.L.elec_busbar_main) s7
	'--- frecce
	(L.L.lights_sw_blinker) (L.L.lights_sw_warnblinker) || l7 &&
	{if}
		(L.L.lights_blinktimer) (L.S.Timegap) + (S.L.lights_blinktimer)
		0.74 >
		{if}
			0 (S.L.lights_blinktimer)
		{endif}
		(L.L.lights_blinktimer) 0.39 < s1
	{else}
		0 (S.L.lights_blinktimer)
		0 s1
	{endif}
	l1 (L.L.blinkgeber) = !
	{if}
		l1
		{if}
			(T.L.ev_freccia_tic)
		{else}
			(T.L.ev_freccia_tac)
		{endif}
	{endif}
	l1 (S.L.blinkgeber)
	l1 (L.L.lights_sw_blinker) 0 < (L.L.lights_sw_warnblinker) || && (S.L.lights_blinker_l)
	l1 (L.L.lights_sw_blinker) 0 > (L.L.lights_sw_warnblinker) || && (S.L.lights_blinker_r)
	l1 (L.L.lights_sw_warnblinker) && (S.L.lights_warn)
	'ritorno automatico della leva con lo sterzo
	(L.L.AI) !
	{if}
		(L.L.Axle_Steering_0_L) (L.L.lights_sw_blinker) * 0.16 >
		{if}
			1 (S.L.ec_frecce_sterzo)
		{endif}
		(L.L.ec_frecce_sterzo) (L.L.Axle_Steering_0_L) (L.L.lights_sw_blinker) * 0.04 < &&
		{if}
			0 (S.L.lights_sw_blinker) (S.L.ec_frecce_sterzo)
		{endif}
	{endif}
	RAMP<leva_frecce|(L.L.lights_sw_blinker)|8>
	'--- fari
	(L.L.lights_stand) l7 && (S.L.lights_pos_on)
	(L.L.lights_abbl) l7 && (S.L.lights_abbl_on)
	(L.L.lights_abbl_on) (L.L.lights_fern) && (S.L.lights_fern_on)
	(L.L.lights_abbl_on) (L.L.lights_fern_on) ! && (S.L.lights_abbl_fascio)
	-1 (S.L.Spot_Select)
	(L.L.lights_abbl_on)
	{if}
		(L.L.lights_fern_on) (S.L.Spot_Select)
	{endif}
	(L.L.Brake) 0.03 > (L.L.bremse_halte) || (L.L.ec_retarder) 0.1 > || (L.L.AI_Brakelight) 0 > || l7 && (S.L.lights_brems)
	(L.L.antrieb_getr_gangwahl) 0 = l7 && (S.L.lights_retro)
	(L.L.lights_nebbia) (L.L.lights_abbl_on) && (S.L.lights_nebbia_on)
	RAMP<luce_strum|(L.L.lights_pos_on) (L.L.ec_reostato) 0.88 * 0.12 + *|4>
	'--- gradini accesi a porte aperte, luci notturne azzurre, plafoniere
	(L.L.lights_gradini) l7 && (L.L.ec_porte_aperte) 0.03 > && (S.L.lights_gradini_on)
	RAMP<lights_gradini_v|(L.L.lights_gradini_on)|5>
	(L.L.lights_notte) l7 && (S.L.lights_notte_on)
	RAMP<lights_notte_v|(L.L.lights_notte_on) (L.L.lights_int) ! &&|4>
	(L.L.lights_notte_on) 2 * (S.L.lights_plaf)
	(L.L.lights_int) l7 &&
	{if}
		1 (S.L.lights_plaf)
	{endif}
	'--- interno
	(L.L.lights_int) l7 && s2
	RAMP<lights_int_v|l2|6>
	l2 (S.L.lights_int_on)
	(L.L.lights_aut) l7 && s2
	(L.L.ec_porte_aperte) 0.05 > (L.L.lights_pos_on) && l2 || (S.L.lights_aut_on)
	RAMP<lights_aut_v|(L.L.lights_aut_on)|6>
	(L.L.lights_int_v) 0.55 * (L.L.lights_aut_v) 0.30 * max (L.L.lights_notte_v) 0.10 * max (S.L.lights_cabina_v)
	'--- tergicristalli: 1 intermittente, 2 lento, 3 veloce
	(L.L.wiper_wash)
	{if}
		3 (S.L.ec_lava_passate)
		0 (S.L.wiper_pausa)
	{endif}
	(L.L.wiper_mode) 0 > (L.L.ec_lava_passate) 0 > || l7 && (L.L.wiper_fase) 0 > ||
	{if}
		1.0 s3
		(L.L.wiper_mode) 3 =
		{if}
			1.6 s3
		{endif}
		(L.L.wiper_pausa) 0 <=
		{if}
			(L.L.wiper_fase) 0 =
			{if}
				(T.L.ev_tergi)
			{endif}
			(L.L.wiper_fase) (L.S.Timegap) l3 * 1.5 / + (S.L.wiper_fase)
			1 >=
			{if}
				0 (S.L.wiper_fase)
				(L.L.ec_lava_passate) 1 - 0 max (S.L.ec_lava_passate)
				(L.L.wiper_mode) 1 = (L.L.ec_lava_passate) 0 = &&
				{if}
					3.5 (S.L.wiper_pausa)
				{endif}
			{endif}
		{endif}
	{endif}
	(L.L.wiper_pausa) (L.S.Timegap) - 0 max (S.L.wiper_pausa)
	1 (L.L.wiper_fase) 2 * pi * pi 2 / + sin - 2 / (S.L.wiper_pos)
{end}
'Acqua sui vetri, da 0 a 1: la pioggia li bagna, col sereno si asciugano (PrecipRate diventa negativo).
'openOMSI disegna da solo le gocce e la zona pulita dalle spazzole; il parabrezza ha un valore suo per OMSI 2.
{macro:ec_pioggia_frame}
	(L.S.Timegap) (L.L.PrecipRate) * s0
	(L.L.Rain_Window_Norm_Wetness) l0 + 0 max 1 min (S.L.Rain_Window_Norm_Wetness)
	(S.L.Rain_Window_Front_Wetness)
	(L.L.Rain_Window_Wiped_Wetness) l0 + (L.L.wiper_wash) (L.S.Timegap) * 2 * + s1
	(L.L.wiper_fase) 0 >
	{if}
		l1 1 (L.S.Timegap) 8 * - 0 max * s1
	{endif}
	l1 0 max 1 min (S.L.Rain_Window_Wiped_Wetness)
{end}
''')
ALL += w('ec_cabina.osc', '''
'Comandi della plancia e del salone: ogni pezzo che si muove ha qui il suo evento
{macro:ec_comandi_init}
	1 (S.L.ec_display) (S.L.lights_gradini) (S.L.ec_riscald) (S.L.ec_reostato)
	(L.S.Weather_Temperature) 24 > (S.L.ec_clima)
	0.42 (S.L.ec_temp_sel)
	0.5 (S.L.ec_ventola)
	20 (S.L.ec_acceso_t)
{end}
{trigger:Retronebbia}
	(L.L.lights_nebbia) ! (S.L.lights_nebbia)
	(T.L.ev_interruttore)
{end}
{trigger:Specchi_riscaldati}
	(L.L.ec_specchi) ! (S.L.ec_specchi)
	(T.L.ev_interruttore)
{end}
{trigger:Indicatori_di_linea}
	(L.L.ec_display) ! (S.L.ec_display)
	(T.L.ev_interruttore)
{end}
{trigger:Luce_gradini}
	(L.L.lights_gradini) ! (S.L.lights_gradini)
	(T.L.ev_interruttore)
{end}
{trigger:Luci_notturne}
	(L.L.lights_notte) ! (S.L.lights_notte)
	(T.L.ev_interruttore)
{end}
{trigger:Aria_condizionata}
	(L.L.ec_clima) ! (S.L.ec_clima)
	(T.L.ev_interruttore)
{end}
{trigger:Riscaldamento}
	(L.L.ec_riscald) ! (S.L.ec_riscald)
	(T.L.ev_interruttore)
{end}
{trigger:Tendina_parasole}
	(L.L.ec_tendina) ! (S.L.ec_tendina)
	(T.L.ev_tendina)
{end}
{trigger:Finestrino_autista}
	(L.L.ec_finestrino) ! (S.L.ec_finestrino)
	(T.L.ev_finestrino)
{end}
{trigger:Bracciolo}
	(L.L.bracciolo_t) ! (S.L.bracciolo_t)
	(T.L.ev_sportello)
{end}
{trigger:Cassetto}
	(L.L.cassetto_t) ! (S.L.cassetto_t)
	(T.L.ev_sportello)
{end}
{trigger:Armadietto}
	(L.L.armadietto_t) ! (S.L.armadietto_t)
	(T.L.ev_sportello)
{end}
{trigger:Vano_bagagli_sinistro_anteriore}
	(L.L.sportello_sx_ant_t) ! (S.L.sportello_sx_ant_t)
	(T.L.ev_vano)
{end}
{trigger:Vano_bagagli_sinistro_centrale}
	(L.L.sportello_sx_cen_t) ! (S.L.sportello_sx_cen_t)
	(T.L.ev_vano)
{end}
{trigger:Vano_bagagli_sinistro_posteriore}
	(L.L.sportello_sx_post_t) ! (S.L.sportello_sx_post_t)
	(T.L.ev_vano)
{end}
{trigger:Vano_bagagli_destro_anteriore}
	(L.L.sportello_dx_ant_t) ! (S.L.sportello_dx_ant_t)
	(T.L.ev_vano)
{end}
{trigger:Vano_bagagli_destro_posteriore}
	(L.L.sportello_dx_post_t) ! (S.L.sportello_dx_post_t)
	(T.L.ev_vano)
{end}

'prova delle spie e tasti che tornano da soli
{trigger:Prova_spie}
	1 (S.L.ec_provaspie)
	(T.L.ev_interruttore)
{end}
{trigger:Prova_spie_off}
	0 (S.L.ec_provaspie)
{end}
'arresto di emergenza: spegne il motore, accende le quattro frecce, impedisce l\'\'avviamento
{trigger:Arresto_emergenza}
	(L.L.ec_emergenza_t) ! (S.L.ec_emergenza_t) (S.L.lights_sw_warnblinker)
	(L.L.ec_emergenza_t)
	{if}
		0 (S.L.engine_injection_on) (S.L.engine_starter)
		2 (S.L.ec_msg)
		4 (S.L.ec_msg_t)
	{endif}
	(T.L.ev_fungo)
{end}
'chiave: primo scatto quadro, tenuta premuta motorino, a motore acceso spegne
{trigger:Chiave}
	(T.L.ev_chiave)
	(L.L.elec_busbar_main_sw) !
	{if}
		1 (S.L.elec_busbar_main_sw)
	{else}
		(M.L.ec_avvia)
	{endif}
{end}
{trigger:Chiave_off}
	0 (S.L.engine_starter)
{end}
'botole sul tetto: una per volta con la maniglia, insieme dal tasto
{trigger:Botole}
	(L.L.ec_botole) ! (S.L.ec_botole) (S.L.botola_0_t) (S.L.botola_1_t)
	(T.L.ev_interruttore)
	(T.L.ev_botola)
{end}
{trigger:Botola_anteriore}
	(L.L.botola_0_t) ! (S.L.botola_0_t)
	(L.L.botola_0_t) (L.L.botola_1_t) || (S.L.ec_botole)
	(T.L.ev_botola)
{end}
{trigger:Botola_posteriore}
	(L.L.botola_1_t) ! (S.L.botola_1_t)
	(L.L.botola_0_t) (L.L.botola_1_t) || (S.L.ec_botole)
	(T.L.ev_botola)
{end}
'manopole rosse sopra le porte: aprono anche senza corrente, a bus fermo
{trigger:Emergenza_porta_anteriore}
	(L.L.valvola_0_t) ! (S.L.valvola_0_t)
	(T.L.ev_leva)
	(L.L.Velocity) abs 5 <
	{if}
		(L.L.valvola_0_t) (S.L.doorTarget_0)
		{if}
			(T.L.ev_porta0_apre)
		{else}
			(T.L.ev_porta0_chiude)
		{endif}
	{endif}
{end}
{trigger:Emergenza_porta_centrale}
	(L.L.valvola_1_t) ! (S.L.valvola_1_t)
	(T.L.ev_leva)
	(L.L.Velocity) abs 5 <
	{if}
		(L.L.valvola_1_t) (S.L.doorTarget_1)
		{if}
			(T.L.ev_porta1_apre)
		{else}
			(T.L.ev_porta1_chiude)
		{endif}
	{endif}
{end}
{trigger:Obliteratrice}
	(L.L.elec_busbar_main)
	{if}
		2.5 (S.L.ec_oblit_t)
		(T.L.ev_oblit)
	{endif}
{end}
{trigger:Azzera_parziale}
	1 (S.L.pt_azzera)
	0 (S.L.ec_parziale)
	(T.L.ev_tasto)
{end}
'orologio: a ogni pressione ora, temperatura esterna, temperatura interna
{trigger:Orologio}
	1 (S.L.pt_orologio)
	(L.L.ec_ora_modo) 1 + (S.L.ec_ora_modo)
	3 >=
	{if}
		0 (S.L.ec_ora_modo)
	{endif}
	(T.L.ev_tasto)
{end}
'manopole e cursori: si trascinano
{trigger:Luminosita_strumenti_drag}
	(L.L.ec_reostato) (L.S.mouse_x) (L.S.mouse_y) - 250 / + 0 max 1 min (S.L.ec_reostato)
{end}
{trigger:Temperatura_drag}
	(L.L.ec_temp_sel) (L.S.mouse_x) 260 / + 0 max 1 min (S.L.ec_temp_sel)
{end}
{trigger:Ventola_drag}
	(L.L.ec_ventola) (L.S.mouse_x) 260 / + 0 max 1 min (S.L.ec_ventola)
{end}
'leva sinistra: clic per gli abbaglianti, in su freccia destra, in giu\'\' freccia sinistra
{trigger:Leva_frecce_e_abbaglianti}
	0 (S.L.ec_trascina) (S.L.ec_mosso)
{end}
{trigger:Leva_frecce_e_abbaglianti_drag}
	(L.L.ec_trascina) (L.S.mouse_y) + (S.L.ec_trascina)
	(L.L.ec_mosso) ! (L.L.ec_trascina) abs 18 > &&
	{if}
		1 (S.L.ec_mosso)
		1 s0
		(L.L.ec_trascina) 0 >
		{if}
			-1 s0
		{endif}
		(L.L.lights_sw_blinker) l0 + -1 max 1 min (S.L.lights_sw_blinker)
		0 (S.L.ec_frecce_sterzo)
		(T.L.ev_interruttore)
	{endif}
{end}
{trigger:Leva_frecce_e_abbaglianti_off}
	(L.L.ec_mosso) !
	{if}
		(L.L.lights_fern) ! (S.L.lights_fern)
		(T.L.ev_tasto)
	{endif}
{end}
'leva del rallentatore: cinque posizioni, 0 - 4
{trigger:Leva_rallentatore}
	(L.L.leva_rallent_t) 1 + (S.L.leva_rallent_t)
	4 >
	{if}
		0 (S.L.leva_rallent_t)
	{endif}
	(T.L.ev_interruttore)
{end}
{trigger:rallentatore_leva_su}
	(L.L.leva_rallent_t) 1 + 4 min (S.L.leva_rallent_t)
	(T.L.ev_interruttore)
{end}
{trigger:rallentatore_leva_giu}
	(L.L.leva_rallent_t) 1 - 0 max (S.L.leva_rallent_t)
	(T.L.ev_interruttore)
{end}

{macro:ec_comandi_frame}
	(L.L.elec_busbar_main) s7
	'--- tempi
	(L.L.ec_msg_t) (L.S.Timegap) - 0 max (S.L.ec_msg_t)
	(L.L.ec_oblit_t) (L.S.Timegap) - 0 max (S.L.ec_oblit_t)
	(L.L.ec_annuncio_t) (L.S.Timegap) - 0 max (S.L.ec_annuncio_t)
	l7
	{if}
		(L.L.ec_acceso_t) (L.S.Timegap) + 60 min (S.L.ec_acceso_t)
	{else}
		0 (S.L.ec_acceso_t) (S.L.ec_abs_ok)
	{endif}
	(L.L.Velocity) abs 12 >
	{if}
		1 (S.L.ec_abs_ok)
	{endif}
	(L.L.ec_parziale) (L.L.Velocity) abs (L.S.Timegap) * 3600 / + (S.L.ec_parziale)
	'--- posizione e luce dei tasti a bilanciere: 1 spia gialla, 2 simbolo illuminato di notte, 3 entrambi
	(L.L.ec_clima) l7 && (S.L.ec_clima_on)
	(L.L.ec_riscald) l7 && (S.L.ec_riscald_on)
	(L.L.ec_specchi) l7 && (S.L.ec_specchi_on)
	(L.L.ec_display) l7 && (S.L.ec_display_acceso)
	(L.L.botola_0_t) (L.L.botola_1_t) || l7 && (S.L.ec_botole_on)
	(L.L.ec_tendina) l7 && (S.L.ec_tendina_on)
	(L.L.ec_finestrino) l7 && (S.L.ec_finestrino_on)
	(L.L.lights_pos_on) 2 * s6
	RAMP<pb_batteria|(L.L.elec_busbar_main_sw)|14>
	(L.L.elec_busbar_main) l7 && l6 + (S.L.kl_batteria)
	RAMP<pb_posizione|(L.L.lights_stand)|14>
	(L.L.lights_pos_on) l7 && l6 + (S.L.kl_posizione)
	RAMP<pb_fari|(L.L.lights_abbl)|14>
	(L.L.lights_abbl_on) l7 && l6 + (S.L.kl_fari)
	RAMP<pb_nebbia|(L.L.lights_nebbia)|14>
	(L.L.lights_nebbia_on) l7 && l6 + (S.L.kl_nebbia)
	RAMP<pb_luce_aut|(L.L.lights_aut)|14>
	(L.L.lights_aut_on) l7 && l6 + (S.L.kl_luce_aut)
	RAMP<pb_specchi|(L.L.ec_specchi)|14>
	(L.L.ec_specchi_on) l7 && l6 + (S.L.kl_specchi)
	RAMP<pb_provaspie|(L.L.ec_provaspie)|14>
	(L.L.ec_provaspie) l7 && l6 + (S.L.kl_provaspie)
	RAMP<pb_display|(L.L.ec_display)|14>
	(L.L.ec_display_acceso) l7 && l6 + (S.L.kl_display)
	RAMP<pb_rallent|(L.L.ec_retarder_sw)|14>
	(L.L.tasto_rall) l7 && l6 + (S.L.kl_rallent)
	RAMP<pb_hazard|(L.L.lights_sw_warnblinker)|14>
	(L.L.lights_warn) l7 && l6 + (S.L.kl_hazard)
	RAMP<pb_gradini|(L.L.lights_gradini)|14>
	(L.L.lights_gradini_on) l7 && l6 + (S.L.kl_gradini)
	RAMP<pb_freno_ferm|(L.L.bremse_halte_sw)|14>
	(L.L.tasto_halte) l7 && l6 + (S.L.kl_freno_ferm)
	RAMP<pb_clima|(L.L.ec_clima)|14>
	(L.L.ec_clima_on) l7 && l6 + (S.L.kl_clima)
	RAMP<pb_riscald|(L.L.ec_riscald)|14>
	(L.L.ec_riscald_on) l7 && l6 + (S.L.kl_riscald)
	RAMP<pb_botole|(L.L.ec_botole)|14>
	(L.L.ec_botole_on) l7 && l6 + (S.L.kl_botole)
	RAMP<pb_avviso|(L.L.ec_annuncio)|14>
	(L.L.ec_annuncio) l7 && l6 + (S.L.kl_avviso)
	RAMP<pb_salone|(L.L.lights_int)|14>
	(L.L.lights_int_on) l7 && l6 + (S.L.kl_salone)
	RAMP<pb_notte|(L.L.lights_notte)|14>
	(L.L.lights_notte_on) l7 && l6 + (S.L.kl_notte)
	RAMP<pb_tendina|(L.L.ec_tendina)|14>
	(L.L.ec_tendina_on) l7 && l6 + (S.L.kl_tendina)
	RAMP<pb_finestrino|(L.L.ec_finestrino)|14>
	(L.L.ec_finestrino_on) l7 && l6 + (S.L.kl_finestrino)
	'--- pulsanti
	RAMP<pt_est|0|6>
	RAMP<pt_porta1|0|6>
	RAMP<pt_porta2|0|6>
	RAMP<pt_orologio|0|6>
	RAMP<pt_gear_D|0|6>
	RAMP<pt_gear_N|0|6>
	RAMP<pt_gear_R|0|6>
	RAMP<pt_azzera|0|6>
	RAMP<pt_microfono|0|1.2>
	'--- pezzi mobili
	RAMP<ec_emergenza|(L.L.ec_emergenza_t)|10>
	RAMP<botola_0|(L.L.botola_0_t)|0.7>
	RAMP<botola_1|(L.L.botola_1_t)|0.7>
	RAMP<valvola_0|(L.L.valvola_0_t)|5>
	RAMP<valvola_1|(L.L.valvola_1_t)|5>
	RAMP<sportello_sx_ant|(L.L.sportello_sx_ant_t)|0.75>
	RAMP<sportello_sx_cen|(L.L.sportello_sx_cen_t)|0.75>
	RAMP<sportello_sx_post|(L.L.sportello_sx_post_t)|0.75>
	RAMP<sportello_dx_ant|(L.L.sportello_dx_ant_t)|0.75>
	RAMP<sportello_dx_post|(L.L.sportello_dx_post_t)|0.75>
	RAMP<bracciolo|(L.L.bracciolo_t)|2.2>
	RAMP<cassetto|(L.L.cassetto_t)|2>
	RAMP<armadietto|(L.L.armadietto_t)|2>
	RAMP<finestrino|(L.L.ec_finestrino)|0.8>
	RAMP<tendina|(L.L.ec_tendina)|0.6>
	RAMP<leva_tergi|(L.L.wiper_mode)|14>
	RAMP<leva_rallent|(L.L.leva_rallent_t)|14>
	RAMP<chiave_pos|(L.L.elec_busbar_main_sw) (L.L.engine_starter) +|12>
	(C.L.ec_avs) (S.L.ec_avs_v)
	l7 (L.L.ec_oblit_t) 0 > 1 + * (S.L.ec_oblit_st)
	'--- ventilatore del clima
	(L.L.ec_clima_on) (L.L.ec_riscald_on) || (L.L.ec_ventola) * s0
	RAMP<ec_ventola_v|l0|0.9>
	(L.L.ec_ventola_v) 0.35 * 0.72 + (S.L.ec_ventola_s)
	0 (S.L.ec_mai)
{end}

{macro:ec_cabina_frame}
	(L.L.elec_busbar_main) s7
	'--- lancette, con le scale dei quadranti
	(L.L.Velocity) abs 125 min l7 * s0
	l0 20 >
	{if}
		l0 20 - 2.39 * 115 - s1
	{else}
		l0 0.9 * 133 - s1
	{endif}
	LAG<lanc_speed|l1|8>
	(L.L.engine_n) 3000 min l7 * s0
	l0 500 >
	{if}
		l0 500 - 0.092 * 104 - s1
	{else}
		l0 0.042 * 125 - s1
	{endif}
	LAG<lanc_rpm|l1|10>
	LAG<lanc_olio|(L.L.engine_on) (L.L.engine_n) 0.0016 * 2.2 + 6 min * 21 * 105 -|3>
	LAG<lanc_aria|(L.L.ec_aria) 12 min 17.5 * 105 -|3>
	LAG<lanc_fuel|(L.L.tank_percent) l7 * 210 * 105 -|2>
	LAG<lanc_temp|(L.L.engine_temperature) 40 max 120 min 40 - l7 * 2.625 * 105 -|2>
	'--- spie: tutte accese per due secondi quando si da\'\' corrente e con il tasto di prova
	(L.L.ec_provaspie) (L.L.ec_acceso_t) 2.2 < || l7 && s5
	(L.L.lights_blinker_l) l7 && l5 || (S.L.spia_fr_sx)
	(L.L.lights_blinker_r) l7 && l5 || (S.L.spia_fr_dx)
	(L.L.lights_fern_on) l7 && l5 || (S.L.spia_abbagl)
	(L.L.lights_abbl_on) l7 && l5 || (S.L.spia_anabb)
	(L.L.lights_pos_on) l7 && l5 || (S.L.spia_posiz)
	(L.L.lights_nebbia_on) l7 && l5 || (S.L.spia_nebbia)
	(L.L.lights_retro) l7 && l5 || (S.L.spia_retro)
	(L.L.engine_on) ! (L.L.engine_temperature) 45 < && (L.L.ec_acceso_t) 7 < && l7 && l5 || (S.L.spia_preris)
	(L.L.bremse_feststell) l7 && l5 || (S.L.spia_freno)
	(L.L.bremse_halte) l7 && l5 || (S.L.spia_freno_f)
	(L.L.ec_aria) 5.5 < (L.L.engine_temperature) 104 > || (L.L.ec_emergenza_t) || l7 && l5 || (S.L.spia_stop)
	(L.L.ec_aria) 5.5 < l7 && l5 || (S.L.spia_aria)
	(L.L.engine_on) ! l7 && l5 || (S.L.spia_olio)
	(L.L.engine_on) ! l7 && l5 || (S.L.spia_batteria)
	(L.L.engine_temperature) 104 > l7 && l5 || (S.L.spia_acqua)
	(L.L.tank_percent) 0.12 < l7 && l5 || (S.L.spia_riserva)
	(L.L.door_0) 0.02 > l7 && l5 || (S.L.spia_porta1)
	(L.L.door_1) 0.02 > l7 && l5 || (S.L.spia_porta2)
	(L.L.haltewunsch) l7 && l5 || (S.L.spia_fermata)
	(L.L.ec_retarder) 0.05 > l7 && l5 || (S.L.spia_rallent)
	(L.L.ec_abs_ok) ! l7 && l5 || (S.L.spia_abs)
	(L.L.ec_msg_t) 0 > (L.L.ec_msg) 1 = && l7 && l5 || (S.L.spia_cambio)
	(L.L.botola_0) (L.L.botola_1) + 0.02 > l7 && l5 || (S.L.spia_botole)
	(L.L.ec_emergenza_t) (L.L.valvola_0_t) || (L.L.valvola_1_t) || l7 && l5 || (S.L.spia_emerg)
	(L.L.ec_aria) 5.5 < l7 && (L.L.engine_on) && (S.L.ec_cicalino)
	(L.L.lights_retro) (L.L.engine_on) && (S.L.ec_bip_retro)
	'--- tasti illuminati
	(L.L.bremse_halte) (S.L.tasto_halte)
	(L.L.antrieb_getr_gangwahl) 0 = l7 && (S.L.tasto_R)
	(L.L.antrieb_getr_gangwahl) 1 = l7 && (S.L.tasto_N)
	(L.L.antrieb_getr_gangwahl) 2 = l7 && (C.L.ec_avs) ! (L.L.ec_assist) || && (S.L.tasto_D)
	(L.L.doorTarget_0) l7 && (S.L.tasto_p1)
	(L.L.doorTarget_1) (L.L.haltewunsch) || l7 && (S.L.tasto_p2)
	(L.L.ec_retarder_sw) l7 && (S.L.tasto_rall)
	'--- display del cambio: marcia inserita e chilometri; sotto il parziale o un avviso
	l7
	{if}
		(L.L.antrieb_getr_gangwahl) 0 =
		{if}
			"R" (S.$.lcd_testo)
		{else}
			(L.L.antrieb_getr_gangwahl) 1 =
			{if}
				"N" (S.$.lcd_testo)
			{else}
				(C.L.ec_avs)
				{if}
					(L.L.ec_assist)
					{if}
						"A" (L.L.ec_marcia) $IntToStr $+ (S.$.lcd_testo)
					{else}
						(L.L.ec_marcia) $IntToStr (S.$.lcd_testo)
						(L.L.ec_consiglio) (L.L.ec_marcia) = !
						{if}
							(L.$.lcd_testo) ">" $+ (L.L.ec_consiglio) $IntToStr $+ (S.$.lcd_testo)
						{endif}
					{endif}
				{else}
					"D" (L.L.ec_marcia) $IntToStr $+ (S.$.lcd_testo)
				{endif}
			{endif}
		{endif}
		"TRIP " (L.L.ec_parziale) trunc s0 l0 $IntToStr $+ "." $+ (L.L.ec_parziale) l0 - 10 * trunc $IntToStr $+ (S.$.lcd_testo2)
		(L.L.ec_msg_t) 0 >
		{if}
			(L.L.ec_msg) 1 =
			{if}
				"METTI IN N" (S.$.lcd_testo2)
			{else}
				"EMERGENZA" (S.$.lcd_testo2)
			{endif}
		{endif}
		(L.L.kmcounter_km) trunc 1000000 + $IntToStr 1 $cutBegin (S.$.ec_km)
		'orologio digitale
		(L.L.ec_ora_modo) 0 =
		{if}
			(L.S.Time) 3600 / trunc s0
			(L.S.Time) 60 / trunc l0 60 * - s1
			l0 100 + $IntToStr 1 $cutBegin ":" $+ l1 100 + $IntToStr 1 $cutBegin $+ (S.$.ec_ora)
		{else}
			(L.S.Weather_Temperature) s0
			(L.L.ec_ora_modo) 2 =
			{if}
				(L.L.Cabinair_Temp) s0
				"I " (S.$.ec_ora)
			{else}
				"E " (S.$.ec_ora)
			{endif}
			(L.$.ec_ora) l0 0.5 + trunc $IntToStr $+ "C" $+ (S.$.ec_ora)
		{endif}
	{else}
		" " (S.$.lcd_testo) (S.$.lcd_testo2) (S.$.ec_ora) (S.$.ec_km)
	{endif}
	RAMP<freno_mano_pos|(L.L.bremse_feststell)|5>
	'--- clima: il cursore chiede da 16 a 28 gradi; il riscaldamento scalda a motore acceso, il condizionatore rinfresca
	16 (L.L.ec_temp_sel) 12 * + s0
	(L.L.Cabinair_Temp) s1
	(L.S.Weather_Temperature) s2
	(L.L.engine_on) (L.L.ec_ventola_v) 0.04 > && (L.L.ec_riscald_on) && l0 l2 > && (L.L.ec_clima_on) l0 l2 < && (L.L.engine_on) && (L.L.ec_ventola_v) 0.04 > && ||
	{if}
		RAMP<Cabinair_Temp|l0|0.09>
	{else}
		RAMP<Cabinair_Temp|l2|0.004>
	{endif}
	'botole, finestrino e porte aperte lasciano entrare l\'\'aria di fuori
	(L.L.botola_0) (L.L.botola_1) + 0.5 * (L.L.finestrino) 0.4 * + (L.L.door_0) + (L.L.door_1) + s3
	(L.L.Cabinair_Temp) l2 (L.L.Cabinair_Temp) - (L.S.Timegap) * l3 * 0.003 * + (S.L.Cabinair_Temp)
	0.45 (S.L.Cabinair_relHum)
	'--- rumori esterni uditi in cabina: entrano da porte, finestrino e botole
	0.22 (L.L.door_0) 0.5 * + (L.L.door_1) 0.2 * + (L.L.finestrino) 0.42 * + (L.L.botola_0) (L.L.botola_1) + 0.10 * + 1 min (S.L.Snd_OutsideVol)
	1 (S.L.Axle_Springfactor_0_L) (S.L.Axle_Springfactor_0_R) (S.L.Axle_Springfactor_1_L) (S.L.Axle_Springfactor_1_R)
	1 (S.L.wearlifespan)
{end}
''')
digits = ''.join(f'''{{trigger:IBIS_{d}}}
	{d} (S.L.avm_cifra)
	(M.L.avm_tasto_cifra)
{{end}}
''' for d in range(10))
ALL += w('ec_avm.osc', '''
'Computer di bordo: linea, percorso, destinazione, prossima fermata, indicatori
'IBIS_mode: 0 riposo, 1 linea, 2 percorso, 3 destinazione
{macro:ec_avm_init}
	0 (S.L.IBIS_mode) (S.L.IBIS_LinieKurs) (S.L.IBIS_Route) (S.L.IBIS_busstop)
	-1 (S.L.IBIS_RouteIndex) (S.L.IBIS_TerminusIndex) (S.L.target_index_int)
	"" (S.$.avm_dest) (S.$.avm_fermata) (S.$.avm_riga1) (S.$.avm_riga2) (S.$.display_ant_t) (S.$.display_lat_t) (S.$.display_int_t)
{end}
''' + digits + '''
{macro:avm_tasto_cifra}
	(L.L.elec_busbar_main) (L.L.IBIS_mode) 0 > &&
	{if}
		(L.L.avm_numero) 10000 <
		{if}
			(L.L.avm_numero) 10 * (L.L.avm_cifra) + (S.L.avm_numero)
		{endif}
		(T.L.ev_avm)
	{endif}
{end}
{trigger:IBIS_loeschen}
	0 (S.L.avm_numero)
	(T.L.ev_avm)
{end}
{trigger:IBIS_setmode_linie_kurs}
	(L.L.elec_busbar_main)
	{if}
		1 (S.L.IBIS_mode)
		0 (S.L.avm_numero)
		(T.L.ev_avm)
	{endif}
{end}
{trigger:IBIS_setmode_route}
	(L.L.elec_busbar_main)
	{if}
		2 (S.L.IBIS_mode)
		0 (S.L.avm_numero)
		(T.L.ev_avm)
	{endif}
{end}
{trigger:IBIS_setmode_ziel}
	(L.L.elec_busbar_main)
	{if}
		3 (S.L.IBIS_mode)
		0 (S.L.avm_numero)
		(T.L.ev_avm)
	{endif}
{end}
{trigger:IBIS_eingabe}
	(L.L.elec_busbar_main)
	{if}
		(L.L.IBIS_mode) 1 =
		{if}
			(L.L.avm_numero) (S.L.IBIS_LinieKurs)
			(M.L.avm_linea)
		{endif}
		(L.L.IBIS_mode) 2 =
		{if}
			(L.L.avm_numero) (S.L.IBIS_Route)
			(L.L.IBIS_LinieKurs) 100 * (L.L.avm_numero) + (M.V.GetRouteIndex) (S.L.IBIS_RouteIndex) s1
			0 >=
			{if}
				l1 (M.V.GetRouteTerminusIndex) (S.L.IBIS_TerminusIndex)
				0 (S.L.IBIS_busstop)
				(M.L.avm_aggiorna)
			{else}
				(T.L.ev_avm_errore)
			{endif}
		{endif}
		(L.L.IBIS_mode) 3 =
		{if}
			(L.L.avm_numero) (M.V.GetTerminusIndex) s1
			0 >=
			{if}
				l1 (S.L.IBIS_TerminusIndex)
				(M.L.avm_aggiorna)
			{else}
				(T.L.ev_avm_errore)
			{endif}
		{endif}
		0 (S.L.IBIS_mode) (S.L.avm_numero)
		(T.L.ev_avm)
	{endif}
{end}
{trigger:IBIS_vor}
	(L.L.elec_busbar_main)
	{if}
		(L.L.IBIS_RouteIndex) 0 >=
		{if}
			(L.L.IBIS_busstop) 1 + (L.L.IBIS_RouteIndex) (M.V.GetBusstopCount) 1 - min (S.L.IBIS_busstop)
			(M.L.avm_aggiorna)
		{endif}
		(T.L.ev_avm)
	{endif}
{end}
{trigger:IBIS_rueck}
	(L.L.elec_busbar_main)
	{if}
		(L.L.IBIS_busstop) 1 - 0 max (S.L.IBIS_busstop)
		(M.L.avm_aggiorna)
		(T.L.ev_avm)
	{endif}
{end}
{trigger:bus_ziel_plus}
	(L.L.IBIS_TerminusIndex) 1 + (S.L.IBIS_TerminusIndex)
	(M.L.avm_aggiorna)
{end}
{trigger:bus_ziel_minus}
	(L.L.IBIS_TerminusIndex) 1 - -1 max (S.L.IBIS_TerminusIndex)
	(M.L.avm_aggiorna)
{end}
'destinazione assegnata dal gioco ai bus del traffico
{trigger:ai_scheduled_settarget}
	(L.L.AI_target_index) (S.L.IBIS_TerminusIndex)
	(M.L.avm_aggiorna)
	(L.$.SetLineTo) $RemoveSpaces (S.$.avm_linea)
{end}
{macro:avm_linea}
	(L.L.IBIS_LinieKurs) 0 >
	{if}
		(L.L.IBIS_LinieKurs) $IntToStr (S.$.avm_linea)
	{else}
		"" (S.$.avm_linea)
	{endif}
	(L.$.avm_linea) (S.$.SetLineTo)
{end}
{macro:avm_aggiorna}
	(L.L.IBIS_TerminusIndex) (S.L.target_index_int)
	0 >=
	{if}
		(L.L.IBIS_TerminusIndex) 1 (M.V.GetTerminusString) (S.$.avm_dest)
		(L.$.avm_dest) $RemoveSpaces "" $=
		{if}
			(L.L.IBIS_TerminusIndex) 0 (M.V.GetTerminusString) (S.$.avm_dest)
		{endif}
		(L.L.IBIS_TerminusIndex) (M.V.GetTerminusCode) (S.L.IBIS_TerminusCode)
	{else}
		"" (S.$.avm_dest)
	{endif}
	(L.L.AI) !
	{if}
		(M.L.avm_linea)
	{endif}
	"" (S.$.avm_fermata)
	(L.L.IBIS_RouteIndex) 0 >=
	{if}
		(L.L.IBIS_RouteIndex) (L.L.IBIS_busstop) (M.V.GetRouteBusstopIdent) (S.$.avm_ident)
		(L.$.avm_ident) (M.V.GetBusstopIndex) (S.L.avm_ferm_index)
		0 >=
		{if}
			(L.L.avm_ferm_index) 0 (M.V.GetBusstopString) (S.$.avm_fermata)
		{endif}
		(L.$.avm_fermata) $RemoveSpaces "" $=
		{if}
			(L.$.avm_ident) (S.$.avm_fermata)
		{endif}
	{endif}
	(L.$.avm_ident) (S.$.act_busstop)
	1 (S.L.Refresh_Strings)
{end}
{macro:ec_avm_frame}
	(L.L.avm_timer) (L.S.Timegap) + s0
	7 >
	{if}
		0 s0
	{endif}
	l0 (S.L.avm_timer)
	(L.L.elec_busbar_main)
	{if}
		'--- indicatori: linea e destinazione insieme se ci stanno, altrimenti alternati
		(L.$.avm_linea) "" $=
		{if}
			(L.$.avm_dest) (S.$.avm_tot)
		{else}
			(L.$.avm_linea) " " $+ (L.$.avm_dest) $+ (S.$.avm_tot)
			(L.$.avm_tot) $length 16 > (L.L.avm_timer) 2.5 < &&
			{if}
				"LINEA " (L.$.avm_linea) $+ (S.$.avm_tot)
			{else}
				(L.$.avm_tot) $length 16 >
				{if}
					(L.$.avm_dest) (S.$.avm_tot)
				{endif}
			{endif}
		{endif}
		(L.$.avm_tot) 16 $SetLengthC (S.$.display_ant_t) (S.$.display_lat_t)
		'--- pannello interno
		(L.L.haltewunsch) (L.L.avm_timer) 3 < &&
		{if}
			"FERMATA RICHIES." (S.$.display_int_t)
		{else}
			(L.$.avm_fermata) 16 $SetLengthC (S.$.display_int_t)
		{endif}
		(L.L.ec_annuncio_t) 5 >
		{if}
			"PROSSIMA FERMATA" (S.$.display_int_t)
		{else}
			(L.L.ec_annuncio_t) 0 >
			{if}
				(L.$.avm_fermata) 16 $SetLengthC (S.$.display_int_t)
			{endif}
		{endif}
		(L.L.ec_display) !
		{if}
			" " (S.$.display_ant_t) (S.$.display_lat_t) (S.$.display_int_t)
		{endif}
		'--- schermo dell'autista
		(L.L.IBIS_mode) 0 =
		{if}
			(L.$.avm_tot) 16 $SetLengthL (S.$.avm_riga1)
			(L.$.avm_fermata) 16 $SetLengthL (S.$.avm_riga2)
		{else}
			"LINEA?" (S.$.avm_riga1)
			(L.L.IBIS_mode) 2 =
			{if}
				"PERCORSO?" (S.$.avm_riga1)
			{endif}
			(L.L.IBIS_mode) 3 =
			{if}
				"DESTINAZIONE?" (S.$.avm_riga1)
			{endif}
			(L.L.avm_numero) $IntToStr (S.$.avm_riga2)
		{endif}
	{else}
		" " (S.$.display_ant_t) (S.$.display_lat_t) (S.$.display_int_t) (S.$.avm_riga1) (S.$.avm_riga2)
	{endif}
{end}
''')
base = {'ec_coppia_ruota': 13000, 'ec_retarder_coppia': 8200, 'ec_freno_ant': 13900, 'ec_freno_post': 17700, 'ec_freno_mano': 26000}          # N per wheel at full pressure: 63 kN, about 5 m/s2 measured in the game on a level road, empty, pedal down (the retarder joins in; ECE R13 asks 5.0); discs 417 mm in front, drums 410 x 220 behind
TQ = [(0, 310), (500, 665), (800, 1085), (1050, 1540), (1200, 1600), (1450, 1560), (1800, 1375), (2100, 1155), (2250, 620), (2380, 0)]          # sheet of the 380.12.35: 8460.41S, 1600 Nm at 1200, 254 kW (345 CV) at 2100
VAR = {'ec_costanti.txt': ({'ec_avs': 1, 'ec_ponte': 3.42, 'ec_rapporto_retro': 8.04, **base}, {'ec_rapporti': list(enumerate((8.73, 6.38, 4.63, 3.44, 2.54, 1.86, 1.35, 1.00), 1)), 'ec_coppia_max': TQ}),
       'ec_costanti_aut.txt': ({'ec_avs': 0, 'ec_ponte': 4.10, 'ec_rapporto_retro': 4.84, **base}, {'ec_rapporti': [(1, 3.43), (2, 2.01), (3, 1.42), (4, 1.0), (5, .83)], 'ec_coppia_max': [(a, round(b * .86)) for a, b in TQ]})}
for fn, (consts, curves) in VAR.items(): w(fn, '\n'.join(f'[const]\n{k}\n{v}\n' for k, v in consts.items()) + '\n' + '\n'.join(f'[newcurve]\n{k}\n' + ''.join(f'\n[pnt]\n{a}\n{b}\n' for a, b in p) for k, p in curves.items()))
sysv = {x.strip().lower() for f in ('varlist_roadvehicle.txt', 'varlist_system.txt') for x in open(os.environ['OMSI2'] + '/program/' + f, encoding='cp1252')}
sysS = {x.strip().lower() for x in open(os.environ['OMSI2'] + '/program/stringvarlist_roadvehicle.txt', encoding='cp1252')}
num = sorted({v for v in re.findall(r'\((?:L|S)\.L\.([^)]+)\)', ALL) if v.lower() not in sysv}, key=str.lower); st = sorted({v for v in re.findall(r'\((?:L|S)\.\$\.([^)]+)\)', ALL) if v.lower() not in sysS})
w('ec_variabili.txt', '\n'.join(num) + '\n'); w('ec_stringhe.txt', '\n'.join(st) + '\n')
used = set(re.findall(r'\(C\.L\.(\w+)\)', ALL)), set(re.findall(r'\(F\.L\.(\w+)\)', ALL)); assert used[0] <= set(consts) and used[1] <= set(curves), used
mac = set(re.findall(r'\(M\.L\.(\w+)\)', ALL)) - set(re.findall(r'\{macro:(\w+)\}', ALL)); assert not mac, mac
read = set(re.findall(r'\(L\.L\.([^)]+)\)', ALL)) - set(re.findall(r'\(S\.L\.([^)]+)\)', ALL)); print('lette mai scritte:', sorted(r for r in read if r.lower() not in sysv))
print(len(num), 'variabili', len(st), 'stringhe; eventi sonori:', sorted(set(re.findall(r'\(T\.L\.(\w+)\)', ALL))))
