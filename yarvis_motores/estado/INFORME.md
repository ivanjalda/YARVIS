# Informe de YARVIS (motores de control)

Actualizado: 2026-12-09T22:36:23Z · generado por `yarvis_motores/ejecutar.py` · lectura solo de repositorios públicos.

**Motores en marcha esta vuelta:** 19 de los 19 anteriores funcionan; este informe es el motor 20 de 20.

## Qué mirar primero (por negocio)

| Negocio | Puntos | Procesos caídos | Director | PR | Issues | Commits 7 d | Redes |
|---|---|---|---|---|---|---|---|
| LinguaTurbo | 11.7 | 2 | al día | 0 | 0 | 100+ | auto_con_veto |
| SportEVLab | 10.4 | 1 | al día | 9 | 0 | 100+ | auto_con_veto |
| DAZMOND | 8.0 | 0 | al día | 1 | 0 | 100+ | auto_con_veto |
| Study Analytic | 7.7 | 0 | al día | 3 | 0 | 100+ | auto_con_veto |
| Aurora Alma | 6.4 | 0 | al día | 2 | 0 | 36 | pedir_permiso |
| DAZ Premium Fit | 5.7 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| DAZ Performance | 5.7 | 0 | al día | 3 | 0 | 100+ | auto_con_veto |
| RealTribu | 5.4 | 0 | al día | 13 | 0 | 63 | auto_con_veto |
| SingVoz | 5.4 | 0 | al día | 4 | 0 | 99 | auto_con_veto |
| Promozia | 5.4 | 0 | al día | 9 | 0 | 100+ | auto_con_veto |
| VisaGlobo | 5.4 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| LotoPulse | 5.4 | 0 | al día | 2 | 0 | 98 | auto_con_veto |
| Valmont | 4.4 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| Nexus Terminal | 4.4 | 0 | al día | 1 | 0 | 92 | auto_con_veto |
| Equity Intrinsic | 4.4 | 0 | al día | 1 | 0 | 100+ | auto_con_veto |
| NichoPro | 3.4 | 0 | al día | 0 | 0 | 74 | auto_con_veto |

## Lo que cuenta cada motor

1. **salud_negocios** [OK] — 3 procesos en fallo de 154 revisados en 16 negocios
2. **directores** [OK] — 0 directores sin actualizar a tiempo; 0 sin archivo de estado
3. **ordenes** [OK] — 0 órdenes pendientes, 0 sin respuesta; 1 negocios con ordenes.json
4. **cola** [OK] — 46 puntos: 4 a_medias, 2 en_curso, 1 espera, 38 hecho, 1 pendiente
5. **cola_por_negocio** [OK] — 0 negocios sin punto propio en la cola; más cargados: Equity Intrinsic (7), RealTribu (7), LinguaTurbo (7)
6. **autorizaciones** [OK] — 174 autorizaciones numeradas y 122 líneas «También»; 54 nuevas desde la última vuelta
7. **propuestas_respaldo** [OK] — 5 propuestas pendientes de revisión de 12 guardadas
8. **registro_actividad** [OK] — 369 líneas en el registro (127 fechadas hoy, 104 sin fecha); media 66.2/día; 0 negocios sin mención
9. **fallos_repetidos** [OK] — 0 procesos con 3+ fallos seguidos en 16 repos
10. **duracion_workflows** [OK] — 6 procesos más lentos de lo normal de 111 medidos
11. **commits_negocio** [OK] — 1462 commits en 7 días; 0 negocios sin cambios
12. **pr_abiertas** [OK] — 48 pull requests abiertas, 8 con más de 3 días
13. **issues** [OK] — 0 issues abiertas en 16 repos, 0 nuevas
14. **telegram_ruido** [OK] — 0 avisos leídos en 153 estados; 0 repetidos 3+ veces; 16 envíos en 24 h
15. **secretos_faltantes** [OK] — 71 nombres de secretos distintos en uso; 174 usos de secretos que constan como pendientes en autorizaciones.md
16. **kits** [OK] — 16 de 16 negocios con kit; 0 sin kit; 0 con menos de 4 plataformas preparadas
17. **publicar_redes** [OK] — publicar_redes: auto_con_veto ×15, pedir_permiso ×1
18. **idiomas_webs** [OK] — 16 de 16 repos con inglés y español detectados
20. **aprendizaje** [OK] — 19 motores con memoria; primeros en prioridad: LinguaTurbo, SportEVLab, DAZMOND

## Avisos activos

- LinguaTurbo: el proceso «Motores extra» ha fallado en su última vuelta.
- SportEVLab: el proceso «Revision diaria» ha fallado en su última vuelta.
- DAZ Performance: «DAZ Redes · Publicación diaria» vuelve a funcionar.
- DAZMOND: «Médico (mantenimiento cada hora) y mejora diaria» vuelve a funcionar.
- DAZMOND: «Tienda cada hora (bot, diseños, productos y pedidos)» vuelve a funcionar.
- Esperan tu sí 174 autorizaciones (la lista está en noche/autorizaciones.md).
- Hay 5 propuesta(s) de las IA de respaldo sin revisar por Claude; la más antigua tiene 2 días.
- DAZMOND: «Médico (mantenimiento cada hora) y mejora diaria» tarda 6.8 min y lo normal eran 4.1 min.
- DAZMOND: «Publicar la web» tarda 10.8 min y lo normal eran 2.4 min.
- DAZ Premium Fit: «Publicar en redes (Facebook, Instagram, Threads y TikTok)» tarda 3.3 min y lo normal eran 0.5 min.
- DAZ Performance: «DAZ Guardián (revisa, repara y relanza motores cada 2 horas)» tarda 2.9 min y lo normal eran 0.3 min.
- Hay 8 pull request(s) abiertas desde hace más de 3 días (la más antigua: DAZMOND #1, 3 días).
- Nexus Terminal: la regla de publicar en redes pasó de «pedir_permiso» a «auto_con_veto».
- Equity Intrinsic: la regla de publicar en redes pasó de «pedir_permiso» a «auto_con_veto».
- RealTribu: la regla de publicar en redes pasó de «pedir_permiso» a «auto_con_veto».
- SportEVLab: la regla de publicar en redes pasó de «pedir_permiso» a «auto_con_veto».

## Lo que han aprendido

- autorizaciones: recuerda primera_vez (262) · peso 1.0 · aporta datos nuevos
- cola: recuerda desde (46) · peso 1.0 · aporta datos nuevos
- cola_por_negocio: todavía no recuerda nada · peso 0.85 · sin cambios recientes
- commits_negocio: recuerda ritmo_7d (16) · peso 1.0 · aporta datos nuevos
- directores: recuerda fechas (16) · peso 1.0 · aporta datos nuevos
- duracion_workflows: recuerda tiempos (111) · peso 1.3 · aporta datos nuevos
- fallos_repetidos: recuerda desde (0) · peso 1.0 · aporta datos nuevos
- idiomas_webs: recuerda portadas (16) · peso 0.85 · sin cambios recientes
- informe_yarvis: todavía no recuerda nada · peso 1.2 · aporta datos nuevos
- issues: recuerda vistas (0) · peso 1.0 · aporta datos nuevos
- kits: todavía no recuerda nada · peso 0.85 · sin cambios recientes
- ordenes: recuerda primera_vez (0) · peso 0.85 · sin cambios recientes
- pr_abiertas: todavía no recuerda nada · peso 1.0 · aporta datos nuevos
- propuestas_respaldo: todavía no recuerda nada · peso 1.0 · aporta datos nuevos
- publicar_redes: recuerda valores (16) · peso 1.0 · aporta datos nuevos
- registro_actividad: recuerda media_diaria (1) · peso 1.15 · aporta datos nuevos
- salud_negocios: recuerda fallando (3), tasa_fallo (154) · peso 1.0 · aporta datos nuevos
- secretos_faltantes: recuerda por_sha (153) · peso 1.4 · aporta datos nuevos
- telegram_ruido: recuerda max_envios_24h (1) · peso 0.85 · sin cambios recientes
