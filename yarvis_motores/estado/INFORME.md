# Informe de YARVIS (motores de control)

Actualizado: 2026-12-13T04:43:21Z · generado por `yarvis_motores/ejecutar.py` · lectura solo de repositorios públicos.

**Motores en marcha esta vuelta:** 19 de los 19 anteriores funcionan; este informe es el motor 20 de 20.

## Qué mirar primero (por negocio)

| Negocio | Puntos | Procesos caídos | Director | PR | Issues | Commits 7 d | Redes |
|---|---|---|---|---|---|---|---|
| Equity Intrinsic | 18.0 | 1 | al día | 1 | 0 | 100+ | auto_con_veto |
| LinguaTurbo | 16.5 | 1 | al día | 0 | 1 | 100+ | auto_con_veto |
| Study Analytic | 13.5 | 0 | al día | 3 | 0 | 100+ | auto_con_veto |
| RealTribu | 12.0 | 0 | al día | 13 | 0 | 78 | auto_con_veto |
| SportEVLab | 12.0 | 0 | al día | 9 | 0 | 100+ | auto_con_veto |
| SingVoz | 12.0 | 0 | al día | 4 | 0 | 100+ | auto_con_veto |
| DAZ Performance | 10.5 | 0 | al día | 3 | 0 | 100+ | auto_con_veto |
| Promozia | 10.5 | 0 | al día | 9 | 0 | 100+ | auto_con_veto |
| LotoPulse | 10.5 | 0 | al día | 2 | 0 | 100+ | auto_con_veto |
| Aurora Alma | 10.5 | 0 | al día | 2 | 0 | 38 | pedir_permiso |
| DAZMOND | 9.0 | 0 | al día | 1 | 0 | 100+ | auto_con_veto |
| DAZ Premium Fit | 9.0 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| Nexus Terminal | 7.5 | 0 | al día | 1 | 0 | 100+ | auto_con_veto |
| VisaGlobo | 7.5 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| Valmont | 6.0 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| NichoPro | 4.5 | 0 | al día | 0 | 0 | 82 | auto_con_veto |

## Lo que cuenta cada motor

1. **salud_negocios** [OK] — 2 procesos en fallo de 144 revisados en 16 negocios
2. **directores** [OK] — 0 directores sin actualizar a tiempo; 0 sin archivo de estado
3. **ordenes** [OK] — 0 órdenes pendientes, 0 sin respuesta; 1 negocios con ordenes.json
4. **cola** [OK] — 46 puntos: 4 a_medias, 2 en_curso, 1 espera, 38 hecho, 1 pendiente
5. **cola_por_negocio** [OK] — 0 negocios sin punto propio en la cola; más cargados: Equity Intrinsic (7), RealTribu (7), LinguaTurbo (7)
6. **autorizaciones** [OK] — 214 autorizaciones numeradas y 135 líneas «También»; 0 nuevas desde la última vuelta
7. **propuestas_respaldo** [OK] — 17 propuestas pendientes de revisión de 22 guardadas
8. **registro_actividad** [OK] — 271 líneas en el registro (0 fechadas hoy, 104 sin fecha); media 83.5/día; 0 negocios sin mención
9. **fallos_repetidos** [OK] — 2 procesos con 3+ fallos seguidos en 16 repos
10. **duracion_workflows** [OK] — 3 procesos más lentos de lo normal de 135 medidos
11. **commits_negocio** [OK] — 1498 commits en 7 días; 0 negocios sin cambios
12. **pr_abiertas** [OK] — 48 pull requests abiertas, 48 con más de 3 días
13. **issues** [OK] — 1 issues abiertas en 16 repos, 0 nuevas
14. **telegram_ruido** [OK] — 0 avisos leídos en 314 estados; 0 repetidos 3+ veces; 55 envíos en 24 h
15. **secretos_faltantes** [OK] — 72 nombres de secretos distintos en uso; 178 usos de secretos que constan como pendientes en autorizaciones.md
16. **kits** [OK] — 16 de 16 negocios con kit; 0 sin kit; 0 con menos de 4 plataformas preparadas
17. **publicar_redes** [OK] — publicar_redes: auto_con_veto ×15, pedir_permiso ×1
18. **idiomas_webs** [OK] — 16 de 16 repos con inglés y español detectados
20. **aprendizaje** [OK] — 19 motores con memoria; primeros en prioridad: Equity Intrinsic, LinguaTurbo, Study Analytic

## Avisos activos

- Cola: el punto 32 lleva más de 3 día(s) «en curso»; conviene revisar que alguien lo siga.
- Cola: el punto 37 lleva más de 3 día(s) «en curso»; conviene revisar que alguien lo siga.
- Cola: el punto 38 sigue pendiente desde hace 3 días.
- Esperan tu sí 214 autorizaciones (la lista está en noche/autorizaciones.md). La más antigua lleva 3 días esperando.
- Hay 17 propuesta(s) de las IA de respaldo sin revisar por Claude; la más antigua tiene 6 días.
- El registro de la noche no tiene ninguna línea fechada de ayer ni de hoy: puede que el trabajo se haya parado.
- Equity Intrinsic: «Mesa de las Leyendas (Legends Table)» lleva 3 fallos seguidos.
- LinguaTurbo: «Motores extra» lleva 16 fallos seguidos.
- DAZ Premium Fit: «Publicar en redes (Facebook, Instagram, Threads y TikTok)» tarda 2.8 min y lo normal eran 0.6 min.
- DAZ Premium Fit: «Motor diario DPF» tarda 23.2 min y lo normal eran 11.5 min.
- Study Analytic: «Motor diario» tarda 7.3 min y lo normal eran 4.3 min.
- Hay 48 pull request(s) abiertas desde hace más de 3 días (la más antigua: DAZMOND #1, 6 días).
- Se enviaron 55 avisos a Telegram en 24 h: es mucho ruido; hay que agruparlos.
- 1 negocios no tienen la regla «auto_con_veto» en publicar_redes: Aurora Alma.

## Fallos que se repiten

- Equity Intrinsic: «Mesa de las Leyendas (Legends Table)» (3 seguidos)
- LinguaTurbo: «Motores extra» (16 seguidos)

## Lo que han aprendido

- autorizaciones: recuerda primera_vez (293) · peso 1.5 · aporta datos nuevos
- cola: recuerda desde (46) · peso 1.5 · aporta datos nuevos
- cola_por_negocio: todavía no recuerda nada · peso 0.6 · sin cambios recientes
- commits_negocio: recuerda ritmo_7d (16) · peso 1.5 · aporta datos nuevos
- directores: recuerda fechas (16) · peso 1.5 · aporta datos nuevos
- duracion_workflows: recuerda tiempos (143) · peso 1.5 · aporta datos nuevos
- fallos_repetidos: recuerda desde (2) · peso 1.5 · aporta datos nuevos
- idiomas_webs: recuerda portadas (16) · peso 0.6 · sin cambios recientes
- informe_yarvis: todavía no recuerda nada · peso 1.5 · aporta datos nuevos
- issues: recuerda vistas (1) · peso 1.5 · aporta datos nuevos
- kits: todavía no recuerda nada · peso 0.6 · sin cambios recientes
- ordenes: recuerda primera_vez (0) · peso 0.6 · sin cambios recientes
- pr_abiertas: todavía no recuerda nada · peso 1.5 · aporta datos nuevos
- propuestas_respaldo: todavía no recuerda nada · peso 1.5 · aporta datos nuevos
- publicar_redes: recuerda valores (16) · peso 1.5 · aporta datos nuevos
- registro_actividad: recuerda media_diaria (1) · peso 1.5 · aporta datos nuevos
- salud_negocios: recuerda fallando (2), tasa_fallo (158) · peso 1.5 · aporta datos nuevos
- secretos_faltantes: recuerda por_sha (153) · peso 1.5 · aporta datos nuevos
- telegram_ruido: recuerda max_envios_24h (1) · peso 1.35 · aporta datos nuevos
