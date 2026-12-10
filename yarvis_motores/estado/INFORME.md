# Informe de YARVIS (motores de control)

Actualizado: 2026-12-10T11:22:55Z · generado por `yarvis_motores/ejecutar.py` · lectura solo de repositorios públicos.

**Motores en marcha esta vuelta:** 19 de los 19 anteriores funcionan; este informe es el motor 20 de 20.

## Qué mirar primero (por negocio)

| Negocio | Puntos | Procesos caídos | Director | PR | Issues | Commits 7 d | Redes |
|---|---|---|---|---|---|---|---|
| LinguaTurbo | 12.5 | 2 | al día | 0 | 1 | 100+ | auto_con_veto |
| SportEVLab | 9.2 | 0 | al día | 9 | 0 | 100+ | auto_con_veto |
| DAZMOND | 8.7 | 0 | al día | 1 | 0 | 100+ | auto_con_veto |
| Study Analytic | 8.4 | 0 | al día | 3 | 0 | 100+ | auto_con_veto |
| Promozia | 7.0 | 0 | al día | 9 | 0 | 100+ | auto_con_veto |
| Aurora Alma | 7.0 | 0 | al día | 2 | 0 | 37 | pedir_permiso |
| DAZ Premium Fit | 6.2 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| DAZ Performance | 6.2 | 0 | al día | 3 | 0 | 100+ | auto_con_veto |
| RealTribu | 5.9 | 0 | al día | 13 | 0 | 65 | auto_con_veto |
| SingVoz | 5.9 | 0 | al día | 4 | 0 | 100+ | auto_con_veto |
| VisaGlobo | 5.9 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| LotoPulse | 5.9 | 0 | al día | 2 | 0 | 100+ | auto_con_veto |
| NichoPro | 5.1 | 0 | al día | 0 | 0 | 76 | auto_con_veto |
| Valmont | 4.8 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| Nexus Terminal | 4.8 | 0 | al día | 1 | 0 | 100+ | auto_con_veto |
| Equity Intrinsic | 4.8 | 0 | al día | 1 | 0 | 100+ | auto_con_veto |

## Lo que cuenta cada motor

1. **salud_negocios** [OK] — 2 procesos en fallo de 156 revisados en 16 negocios
2. **directores** [OK] — 0 directores sin actualizar a tiempo; 0 sin archivo de estado
3. **ordenes** [OK] — 0 órdenes pendientes, 0 sin respuesta; 1 negocios con ordenes.json
4. **cola** [OK] — 46 puntos: 4 a_medias, 2 en_curso, 1 espera, 38 hecho, 1 pendiente
5. **cola_por_negocio** [OK] — 0 negocios sin punto propio en la cola; más cargados: Equity Intrinsic (7), RealTribu (7), LinguaTurbo (7)
6. **autorizaciones** [OK] — 213 autorizaciones numeradas y 131 líneas «También»; 26 nuevas desde la última vuelta
7. **propuestas_respaldo** [OK] — 7 propuestas pendientes de revisión de 14 guardadas
8. **registro_actividad** [OK] — 398 líneas en el registro (30 fechadas hoy, 104 sin fecha); media 73.5/día; 0 negocios sin mención
9. **fallos_repetidos** [OK] — 0 procesos con 3+ fallos seguidos en 16 repos
10. **duracion_workflows** [OK] — 6 procesos más lentos de lo normal de 117 medidos
11. **commits_negocio** [OK] — 1478 commits en 7 días; 0 negocios sin cambios
12. **pr_abiertas** [OK] — 48 pull requests abiertas, 11 con más de 3 días
13. **issues** [OK] — 1 issues abiertas en 16 repos, 0 nuevas
14. **telegram_ruido** [OK] — 0 avisos leídos en 219 estados; 0 repetidos 3+ veces; 41 envíos en 24 h
15. **secretos_faltantes** [OK] — 72 nombres de secretos distintos en uso; 176 usos de secretos que constan como pendientes en autorizaciones.md
16. **kits** [OK] — 16 de 16 negocios con kit; 0 sin kit; 0 con menos de 4 plataformas preparadas
17. **publicar_redes** [OK] — publicar_redes: auto_con_veto ×15, pedir_permiso ×1
18. **idiomas_webs** [OK] — 16 de 16 repos con inglés y español detectados
20. **aprendizaje** [OK] — 19 motores con memoria; primeros en prioridad: LinguaTurbo, SportEVLab, DAZMOND

## Avisos activos

- SportEVLab: «Revision diaria» vuelve a funcionar.
- Esperan tu sí 213 autorizaciones (la lista está en noche/autorizaciones.md). La más antigua lleva 28 h esperando.
- Hay 7 propuesta(s) de las IA de respaldo sin revisar por Claude; la más antigua tiene 3 días.
- DAZMOND: «Médico (mantenimiento cada hora) y mejora diaria» tarda 11.4 min y lo normal eran 4.1 min.
- DAZMOND: «Tienda cada hora (bot, diseños, productos y pedidos)» tarda 19.6 min y lo normal eran 9.2 min.
- DAZ Premium Fit: «Tienda cada hora (bot, diseños, productos y pedidos)» tarda 16.5 min y lo normal eran 10.2 min.
- DAZ Performance: «DAZ Guardián (revisa, repara y relanza motores cada 2 horas)» tarda 2.9 min y lo normal eran 0.3 min.
- Hay 11 pull request(s) abiertas desde hace más de 3 días (la más antigua: DAZMOND #1, 3 días).
- Se enviaron 41 avisos a Telegram en 24 h: es mucho ruido; hay que agruparlos.
- 1 negocios no tienen la regla «auto_con_veto» en publicar_redes: Aurora Alma.

## Lo que han aprendido

- autorizaciones: recuerda primera_vez (288) · peso 1.1 · aporta datos nuevos
- cola: recuerda desde (46) · peso 1.1 · aporta datos nuevos
- cola_por_negocio: todavía no recuerda nada · peso 0.8 · sin cambios recientes
- commits_negocio: recuerda ritmo_7d (16) · peso 1.1 · aporta datos nuevos
- directores: recuerda fechas (16) · peso 1.1 · aporta datos nuevos
- duracion_workflows: recuerda tiempos (121) · peso 1.4 · aporta datos nuevos
- fallos_repetidos: recuerda desde (0) · peso 1.1 · aporta datos nuevos
- idiomas_webs: recuerda portadas (16) · peso 0.8 · sin cambios recientes
- informe_yarvis: todavía no recuerda nada · peso 1.3 · aporta datos nuevos
- issues: recuerda vistas (1) · peso 1.1 · aporta datos nuevos
- kits: todavía no recuerda nada · peso 0.8 · sin cambios recientes
- ordenes: recuerda primera_vez (0) · peso 0.8 · sin cambios recientes
- pr_abiertas: todavía no recuerda nada · peso 1.1 · aporta datos nuevos
- propuestas_respaldo: todavía no recuerda nada · peso 1.1 · aporta datos nuevos
- publicar_redes: recuerda valores (16) · peso 1.1 · aporta datos nuevos
- registro_actividad: recuerda media_diaria (1) · peso 1.25 · aporta datos nuevos
- salud_negocios: recuerda fallando (2), tasa_fallo (157) · peso 1.1 · aporta datos nuevos
- secretos_faltantes: recuerda por_sha (153) · peso 1.5 · aporta datos nuevos
- telegram_ruido: recuerda max_envios_24h (1) · peso 0.95 · aporta datos nuevos
