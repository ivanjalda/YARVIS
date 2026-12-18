# Informe de YARVIS (motores de control)

Actualizado: 2026-12-18T19:03:39Z · generado por `yarvis_motores/ejecutar.py` · lectura solo de repositorios públicos.

**Motores en marcha esta vuelta:** 19 de los 19 anteriores funcionan; este informe es el motor 20 de 20.

## Qué mirar primero (por negocio)

| Negocio | Puntos | Procesos caídos | Director | PR | Issues | Commits 7 d | Redes |
|---|---|---|---|---|---|---|---|
| Equity Intrinsic | 18.0 | 2 | al día | 1 | 0 | 100+ | auto_con_veto |
| DAZ Performance | 13.5 | 0 | al día | 4 | 0 | 100+ | auto_con_veto |
| RealTribu | 12.0 | 0 | al día | 13 | 0 | 65 | auto_con_veto |
| SingVoz | 12.0 | 0 | al día | 4 | 0 | 100+ | auto_con_veto |
| Study Analytic | 12.0 | 0 | al día | 3 | 0 | 92 | auto_con_veto |
| Promozia | 12.0 | 0 | al día | 10 | 0 | 100+ | auto_con_veto |
| LotoPulse | 12.0 | 0 | al día | 2 | 0 | 100+ | auto_con_veto |
| SportEVLab | 10.5 | 0 | al día | 9 | 0 | 100+ | auto_con_veto |
| Aurora Alma | 9.9 | 0 | al día | 2 | 0 | 32 | pedir_permiso |
| DAZMOND | 9.0 | 0 | al día | 2 | 0 | 100+ | auto_con_veto |
| Valmont | 9.0 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| Nexus Terminal | 9.0 | 0 | al día | 1 | 0 | 100+ | auto_con_veto |
| NichoPro | 9.0 | 0 | al día | 0 | 0 | 96 | auto_con_veto |
| LinguaTurbo | 8.5 | 0 | al día | 1 | 1 | 100+ | auto_con_veto |
| DAZ Premium Fit | 7.5 | 0 | al día | 2 | 0 | 100+ | auto_con_veto |
| VisaGlobo | 6.0 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |

## Lo que cuenta cada motor

1. **salud_negocios** [OK] — 2 procesos en fallo de 167 revisados en 16 negocios
2. **directores** [OK] — 0 directores sin actualizar a tiempo; 0 sin archivo de estado
3. **ordenes** [OK] — 0 órdenes pendientes, 0 sin respuesta; 1 negocios con ordenes.json
4. **cola** [OK] — 46 puntos: 1 a_medias, 3 en_curso, 1 espera, 41 hecho
5. **cola_por_negocio** [OK] — 0 negocios sin punto propio en la cola; más cargados: LinguaTurbo (4), Equity Intrinsic (3), RealTribu (3)
6. **autorizaciones** [OK] — 370 autorizaciones numeradas y 174 líneas «También»; 58 nuevas desde la última vuelta
7. **propuestas_respaldo** [OK] — 19 propuestas pendientes de revisión de 50 guardadas
8. **registro_actividad** [OK] — 399 líneas en el registro (50 fechadas hoy, 104 sin fecha); media 49.2/día; 0 negocios sin mención
9. **fallos_repetidos** [OK] — 0 procesos con 3+ fallos seguidos en 16 repos
10. **duracion_workflows** [OK] — 6 procesos más lentos de lo normal de 155 medidos
11. **commits_negocio** [OK] — 1485 commits en 7 días; 0 negocios sin cambios
12. **pr_abiertas** [OK] — 54 pull requests abiertas, 48 con más de 3 días
13. **issues** [OK] — 1 issues abiertas en 16 repos, 0 nuevas
14. **telegram_ruido** [OK] — 0 avisos leídos en 414 estados; 0 repetidos 3+ veces; 60 envíos en 24 h
15. **secretos_faltantes** [OK] — 73 nombres de secretos distintos en uso; 210 usos de secretos que constan como pendientes en autorizaciones.md
16. **kits** [OK] — 16 de 16 negocios con kit; 0 sin kit; 0 con menos de 4 plataformas preparadas
17. **publicar_redes** [OK] — publicar_redes: auto_con_veto ×15, pedir_permiso ×1
18. **idiomas_webs** [OK] — 16 de 16 repos con inglés y español detectados
20. **aprendizaje** [OK] — 19 motores con memoria; primeros en prioridad: Equity Intrinsic, DAZ Performance, RealTribu

## Avisos activos

- Cola: el punto 32 lleva más de 9 día(s) «en curso»; conviene revisar que alguien lo siga.
- Cola: el punto 37 lleva más de 9 día(s) «en curso»; conviene revisar que alguien lo siga.
- Esperan tu sí 370 autorizaciones (la lista está en noche/autorizaciones.md). La más antigua lleva 9 días esperando.
- Hay 19 propuesta(s) de las IA de respaldo sin revisar por Claude; la más antigua tiene 11 días.
- DAZ Premium Fit: «Tienda cada hora (bot, diseños, productos y pedidos)» tarda 109.5 min y lo normal eran 55.8 min.
- DAZ Performance: «DAZ Guardián (revisa, repara y relanza motores cada 2 horas)» tarda 1.7 min y lo normal eran 0.3 min.
- Valmont: «Motores del equipo Bóveda (una pasada diaria, ventas y calidad)» tarda 1.8 min y lo normal eran 0.7 min.
- Equity Intrinsic: «Compras de directivos (formulario 4)» tarda 2.3 min y lo normal eran 0.3 min.
- Hay 48 pull request(s) abiertas desde hace más de 3 días (la más antigua: DAZMOND #1, 12 días).
- Se enviaron 60 avisos a Telegram en 24 h: es mucho ruido; hay que agruparlos.
- 1 negocios no tienen la regla «auto_con_veto» en publicar_redes: Aurora Alma.

## Lo que han aprendido

- autorizaciones: recuerda primera_vez (445) · peso 1.5 · aporta datos nuevos
- cola: recuerda desde (46) · peso 1.5 · aporta datos nuevos
- cola_por_negocio: todavía no recuerda nada · peso 0.3 · sin cambios recientes
- commits_negocio: recuerda ritmo_7d (16) · peso 1.5 · aporta datos nuevos
- directores: recuerda fechas (16) · peso 0.95 · sin cambios recientes
- duracion_workflows: recuerda tiempos (167) · peso 1.5 · aporta datos nuevos
- fallos_repetidos: recuerda desde (0) · peso 1.45 · sin cambios recientes
- idiomas_webs: recuerda portadas (16) · peso 0.3 · sin cambios recientes
- informe_yarvis: todavía no recuerda nada · peso 1.5 · aporta datos nuevos
- issues: recuerda vistas (1) · peso 1.0 · sin cambios recientes
- kits: todavía no recuerda nada · peso 0.3 · sin cambios recientes
- ordenes: recuerda primera_vez (0) · peso 0.3 · sin cambios recientes
- pr_abiertas: todavía no recuerda nada · peso 1.5 · aporta datos nuevos
- propuestas_respaldo: todavía no recuerda nada · peso 1.5 · aporta datos nuevos
- publicar_redes: recuerda valores (16) · peso 0.95 · sin cambios recientes
- registro_actividad: recuerda media_diaria (1) · peso 1.5 · aporta datos nuevos
- salud_negocios: recuerda fallando (2), tasa_fallo (194) · peso 1.5 · aporta datos nuevos
- secretos_faltantes: recuerda por_sha (179) · peso 1.5 · aporta datos nuevos
- telegram_ruido: recuerda max_envios_24h (1) · peso 1.0 · sin cambios recientes
