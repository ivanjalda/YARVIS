# Informe de YARVIS (motores de control)

Actualizado: 2026-12-09T06:53:58Z · generado por `yarvis_motores/ejecutar.py` · lectura solo de repositorios públicos.

**Motores en marcha esta vuelta:** 19 de los 19 anteriores funcionan; este informe es el motor 20 de 20.

## Qué mirar primero (por negocio)

| Negocio | Puntos | Procesos caídos | Director | PR | Issues | Commits 7 d | Redes |
|---|---|---|---|---|---|---|---|
| DAZMOND | 17.3 | 2 | obsoleto 2 días | 1 | 0 | 100+ | auto_con_veto |
| LinguaTurbo | 7.8 | 1 | al día | 0 | 1 | 90 | auto_con_veto |
| DAZ Performance | 6.9 | 1 | al día | 3 | 0 | 100+ | auto_con_veto |
| Nexus Terminal | 5.0 | 0 | al día | 1 | 0 | 78 | pedir_permiso |
| Equity Intrinsic | 5.0 | 0 | al día | 1 | 0 | 100+ | pedir_permiso |
| RealTribu | 5.0 | 0 | al día | 12 | 0 | 45 | pedir_permiso |
| SportEVLab | 5.0 | 0 | al día | 9 | 0 | 100+ | pedir_permiso |
| SingVoz | 5.0 | 0 | al día | 3 | 0 | 82 | pedir_permiso |
| Study Analytic | 5.0 | 0 | al día | 3 | 0 | 89 | pedir_permiso |
| LotoPulse | 5.0 | 0 | al día | 0 | 0 | 89 | pedir_permiso |
| DAZ Premium Fit | 4.0 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| Valmont | 4.0 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| Promozia | 4.0 | 0 | al día | 9 | 0 | 91 | auto_con_veto |
| NichoPro | 4.0 | 0 | al día | 1 | 0 | 63 | pedir_permiso |
| VisaGlobo | 4.0 | 0 | al día | 0 | 0 | 64 | auto_con_veto |
| Aurora Alma | 3.1 | 0 | al día | 2 | 0 | 35 | pedir_permiso |

## Lo que cuenta cada motor

1. **salud_negocios** [OK] — 4 procesos en fallo de 116 revisados en 16 negocios
2. **directores** [OK] — 1 directores sin actualizar a tiempo; 0 sin archivo de estado
3. **ordenes** [OK] — 0 órdenes pendientes, 0 sin respuesta; 1 negocios con ordenes.json
4. **cola** [OK] — 46 puntos: 5 a_medias, 5 en_curso, 1 espera, 34 hecho, 1 pendiente
5. **cola_por_negocio** [OK] — 0 negocios sin punto propio en la cola; más cargados: Valmont (9), DAZMOND (8), DAZ Premium Fit (8)
6. **autorizaciones** [OK] — 108 autorizaciones numeradas y 102 líneas «También»; 0 nuevas desde la última vuelta
7. **propuestas_respaldo** [OK] — 1 propuestas pendientes de revisión de 7 guardadas
8. **registro_actividad** [OK] — 302 líneas en el registro (63 fechadas hoy, 102 sin fecha); media 66.7/día; 0 negocios sin mención
9. **fallos_repetidos** [OK] — 2 procesos con 3+ fallos seguidos en 16 repos
10. **duracion_workflows** [OK] — 0 procesos más lentos de lo normal de 91 medidos
11. **commits_negocio** [OK] — 1326 commits en 7 días; 0 negocios sin cambios
12. **pr_abiertas** [OK] — 45 pull requests abiertas, 0 con más de 3 días
13. **issues** [OK] — 1 issues abiertas en 16 repos, 0 nuevas
14. **telegram_ruido** [OK] — 0 avisos leídos en 106 estados; 0 repetidos 3+ veces; 2 envíos en 24 h
15. **secretos_faltantes** [OK] — 67 nombres de secretos distintos en uso; 79 usos de secretos que constan como pendientes en autorizaciones.md
16. **kits** [OK] — 16 de 16 negocios con kit; 0 sin kit; 0 con menos de 4 plataformas preparadas
17. **publicar_redes** [OK] — publicar_redes: auto_con_veto ×7, pedir_permiso ×9
18. **idiomas_webs** [OK] — 16 de 16 repos con inglés y español detectados
20. **aprendizaje** [OK] — 19 motores con memoria; primeros en prioridad: DAZMOND, LinguaTurbo, DAZ Performance

## Avisos activos

- DAZMOND: su director no se actualiza desde hace 2 días.
- Esperan tu sí 108 autorizaciones (la lista está en noche/autorizaciones.md).
- Hay 1 propuesta(s) de las IA de respaldo sin revisar por Claude; la más antigua tiene 2 días.
- DAZMOND: «Médico (mantenimiento cada hora) y mejora diaria» lleva 4 fallos seguidos.
- DAZMOND: «Tienda cada hora (bot, diseños, productos y pedidos)» lleva 3 fallos seguidos.
- 9 negocios no tienen la regla «auto_con_veto» en publicar_redes: Aurora Alma, Equity Intrinsic, LotoPulse, Nexus Terminal, NichoPro, RealTribu.

## Fallos que se repiten

- DAZMOND: «Médico (mantenimiento cada hora) y mejora diaria» (4 seguidos)
- DAZMOND: «Tienda cada hora (bot, diseños, productos y pedidos)» (3 seguidos)

## Lo que han aprendido

- autorizaciones: recuerda primera_vez (210) · peso 0.95 · sin cambios recientes
- cola: recuerda desde (46) · peso 0.95 · sin cambios recientes
- cola_por_negocio: todavía no recuerda nada · peso 0.95 · sin cambios recientes
- commits_negocio: recuerda ritmo_7d (16) · peso 0.95 · sin cambios recientes
- directores: recuerda fechas (16) · peso 0.95 · sin cambios recientes
- duracion_workflows: recuerda tiempos (91) · peso 1.1 · aporta datos nuevos
- fallos_repetidos: recuerda desde (2) · peso 0.95 · sin cambios recientes
- idiomas_webs: recuerda portadas (16) · peso 0.95 · sin cambios recientes
- informe_yarvis: todavía no recuerda nada · peso 1.0 · aporta datos nuevos
- issues: recuerda vistas (1) · peso 0.95 · sin cambios recientes
- kits: todavía no recuerda nada · peso 0.95 · sin cambios recientes
- ordenes: recuerda primera_vez (0) · peso 0.95 · sin cambios recientes
- pr_abiertas: todavía no recuerda nada · peso 0.95 · sin cambios recientes
- propuestas_respaldo: todavía no recuerda nada · peso 0.95 · sin cambios recientes
- publicar_redes: recuerda valores (16) · peso 0.95 · sin cambios recientes
- registro_actividad: recuerda media_diaria (1) · peso 0.95 · sin cambios recientes
- salud_negocios: recuerda fallando (4), tasa_fallo (116) · peso 0.95 · sin cambios recientes
- secretos_faltantes: recuerda por_sha (130) · peso 1.2 · aporta datos nuevos
- telegram_ruido: recuerda max_envios_24h (1) · peso 0.95 · sin cambios recientes
