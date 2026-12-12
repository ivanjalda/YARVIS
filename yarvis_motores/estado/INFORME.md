# Informe de YARVIS (motores de control)

Actualizado: 2026-12-12T11:54:01Z · generado por `yarvis_motores/ejecutar.py` · lectura solo de repositorios públicos.

**Motores en marcha esta vuelta:** 19 de los 19 anteriores funcionan; este informe es el motor 20 de 20.

## Qué mirar primero (por negocio)

| Negocio | Puntos | Procesos caídos | Director | PR | Issues | Commits 7 d | Redes |
|---|---|---|---|---|---|---|---|
| LinguaTurbo | 15.5 | 1 | al día | 0 | 1 | 100+ | auto_con_veto |
| Study Analytic | 12.8 | 0 | al día | 3 | 0 | 100+ | auto_con_veto |
| Equity Intrinsic | 12.7 | 1 | al día | 1 | 0 | 100+ | auto_con_veto |
| DAZ Performance | 11.4 | 0 | al día | 3 | 0 | 100+ | auto_con_veto |
| RealTribu | 11.3 | 0 | al día | 13 | 0 | 75 | auto_con_veto |
| SportEVLab | 11.3 | 0 | al día | 9 | 0 | 100+ | auto_con_veto |
| DAZMOND | 10.0 | 0 | al día | 1 | 0 | 100+ | auto_con_veto |
| Aurora Alma | 9.9 | 0 | al día | 2 | 0 | 37 | pedir_permiso |
| SingVoz | 9.9 | 0 | al día | 4 | 0 | 100+ | auto_con_veto |
| Promozia | 9.9 | 0 | al día | 9 | 0 | 100+ | auto_con_veto |
| LotoPulse | 8.5 | 0 | al día | 2 | 0 | 100+ | auto_con_veto |
| DAZ Premium Fit | 7.2 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| Valmont | 7.2 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| Nexus Terminal | 7.1 | 0 | al día | 1 | 0 | 100+ | auto_con_veto |
| VisaGlobo | 7.1 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| NichoPro | 4.3 | 0 | al día | 0 | 0 | 82 | auto_con_veto |

## Lo que cuenta cada motor

1. **salud_negocios** [OK] — 2 procesos en fallo de 148 revisados en 16 negocios
2. **directores** [OK] — 0 directores sin actualizar a tiempo; 0 sin archivo de estado
3. **ordenes** [OK] — 0 órdenes pendientes, 0 sin respuesta; 1 negocios con ordenes.json
4. **cola** [OK] — 46 puntos: 4 a_medias, 2 en_curso, 1 espera, 38 hecho, 1 pendiente
5. **cola_por_negocio** [OK] — 0 negocios sin punto propio en la cola; más cargados: Equity Intrinsic (7), RealTribu (7), LinguaTurbo (7)
6. **autorizaciones** [OK] — 214 autorizaciones numeradas y 135 líneas «También»; 0 nuevas desde la última vuelta
7. **propuestas_respaldo** [OK] — 15 propuestas pendientes de revisión de 20 guardadas
8. **registro_actividad** [OK] — 271 líneas en el registro (0 fechadas hoy, 104 sin fecha); media 83.5/día; 0 negocios sin mención
9. **fallos_repetidos** [OK] — 1 procesos con 3+ fallos seguidos en 16 repos
10. **duracion_workflows** [OK] — 5 procesos más lentos de lo normal de 136 medidos
11. **commits_negocio** [OK] — 1494 commits en 7 días; 0 negocios sin cambios
12. **pr_abiertas** [OK] — 48 pull requests abiertas, 47 con más de 3 días
13. **issues** [OK] — 1 issues abiertas en 16 repos, 0 nuevas
14. **telegram_ruido** [OK] — 0 avisos leídos en 314 estados; 0 repetidos 3+ veces; 142 envíos en 24 h
15. **secretos_faltantes** [OK] — 72 nombres de secretos distintos en uso; 178 usos de secretos que constan como pendientes en autorizaciones.md
16. **kits** [OK] — 16 de 16 negocios con kit; 0 sin kit; 0 con menos de 4 plataformas preparadas
17. **publicar_redes** [OK] — publicar_redes: auto_con_veto ×15, pedir_permiso ×1
18. **idiomas_webs** [OK] — 16 de 16 repos con inglés y español detectados
20. **aprendizaje** [OK] — 19 motores con memoria; primeros en prioridad: LinguaTurbo, Study Analytic, Equity Intrinsic

## Avisos activos

- Cola: el punto 32 lleva más de 3 día(s) «en curso»; conviene revisar que alguien lo siga.
- Cola: el punto 37 lleva más de 3 día(s) «en curso»; conviene revisar que alguien lo siga.
- Cola: el punto 38 sigue pendiente desde hace 3 días.
- Esperan tu sí 214 autorizaciones (la lista está en noche/autorizaciones.md). La más antigua lleva 3 días esperando.
- Hay 15 propuesta(s) de las IA de respaldo sin revisar por Claude; la más antigua tiene 5 días.
- El registro de la noche no tiene ninguna línea fechada de ayer ni de hoy: puede que el trabajo se haya parado.
- LinguaTurbo: «Motores extra» lleva 12 fallos seguidos.
- DAZMOND: «Motor diario DAZMOND» tarda 26.2 min y lo normal eran 12.1 min.
- DAZ Premium Fit: «Motor diario DPF» tarda 22.5 min y lo normal eran 11.5 min.
- DAZ Performance: «DAZ Guardián (revisa, repara y relanza motores cada 2 horas)» tarda 3.0 min y lo normal eran 1.6 min.
- Valmont: «Academia (copia de Shopify, cobros, ventas y web)» tarda 2.1 min y lo normal eran 1.0 min.
- Hay 47 pull request(s) abiertas desde hace más de 3 días (la más antigua: DAZMOND #1, 5 días).
- Se enviaron 142 avisos a Telegram en 24 h: es mucho ruido; hay que agruparlos.
- 1 negocios no tienen la regla «auto_con_veto» en publicar_redes: Aurora Alma.

## Fallos que se repiten

- LinguaTurbo: «Motores extra» (12 seguidos)

## Lo que han aprendido

- autorizaciones: recuerda primera_vez (293) · peso 1.4 · aporta datos nuevos
- cola: recuerda desde (46) · peso 1.4 · aporta datos nuevos
- cola_por_negocio: todavía no recuerda nada · peso 0.65 · sin cambios recientes
- commits_negocio: recuerda ritmo_7d (16) · peso 1.4 · aporta datos nuevos
- directores: recuerda fechas (16) · peso 1.4 · aporta datos nuevos
- duracion_workflows: recuerda tiempos (142) · peso 1.5 · aporta datos nuevos
- fallos_repetidos: recuerda desde (1) · peso 1.4 · aporta datos nuevos
- idiomas_webs: recuerda portadas (16) · peso 0.65 · sin cambios recientes
- informe_yarvis: todavía no recuerda nada · peso 1.5 · aporta datos nuevos
- issues: recuerda vistas (1) · peso 1.4 · aporta datos nuevos
- kits: todavía no recuerda nada · peso 0.65 · sin cambios recientes
- ordenes: recuerda primera_vez (0) · peso 0.65 · sin cambios recientes
- pr_abiertas: todavía no recuerda nada · peso 1.4 · aporta datos nuevos
- propuestas_respaldo: todavía no recuerda nada · peso 1.4 · aporta datos nuevos
- publicar_redes: recuerda valores (16) · peso 1.4 · aporta datos nuevos
- registro_actividad: recuerda media_diaria (1) · peso 1.5 · aporta datos nuevos
- salud_negocios: recuerda fallando (2), tasa_fallo (158) · peso 1.4 · aporta datos nuevos
- secretos_faltantes: recuerda por_sha (153) · peso 1.5 · aporta datos nuevos
- telegram_ruido: recuerda max_envios_24h (1) · peso 1.25 · aporta datos nuevos
