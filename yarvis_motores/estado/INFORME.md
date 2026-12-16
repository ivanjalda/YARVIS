# Informe de YARVIS (motores de control)

Actualizado: 2026-12-16T14:38:19Z · generado por `yarvis_motores/ejecutar.py` · lectura solo de repositorios públicos.

**Motores en marcha esta vuelta:** 19 de los 19 anteriores funcionan; este informe es el motor 20 de 20.

## Qué mirar primero (por negocio)

| Negocio | Puntos | Procesos caídos | Director | PR | Issues | Commits 7 d | Redes |
|---|---|---|---|---|---|---|---|
| Equity Intrinsic | 12.0 | 1 | al día | 1 | 0 | 100+ | auto_con_veto |
| DAZMOND | 10.5 | 0 | al día | 1 | 0 | 100+ | auto_con_veto |
| DAZ Performance | 10.5 | 0 | al día | 4 | 0 | 100+ | auto_con_veto |
| RealTribu | 10.5 | 0 | al día | 13 | 0 | 59 | auto_con_veto |
| SportEVLab | 10.5 | 0 | al día | 9 | 0 | 100+ | auto_con_veto |
| SingVoz | 10.5 | 0 | al día | 4 | 0 | 91 | auto_con_veto |
| Study Analytic | 10.5 | 0 | al día | 3 | 0 | 74 | auto_con_veto |
| Promozia | 10.5 | 0 | al día | 10 | 0 | 88 | auto_con_veto |
| LotoPulse | 10.5 | 0 | al día | 2 | 0 | 97 | auto_con_veto |
| Aurora Alma | 10.4 | 0 | al día | 2 | 0 | 24 | pedir_permiso |
| DAZ Premium Fit | 9.0 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| Nexus Terminal | 7.5 | 0 | al día | 1 | 0 | 100+ | auto_con_veto |
| LinguaTurbo | 7.5 | 0 | al día | 0 | 1 | 100+ | auto_con_veto |
| Valmont | 6.0 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| VisaGlobo | 6.0 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| NichoPro | 4.5 | 0 | al día | 0 | 0 | 63 | auto_con_veto |

## Lo que cuenta cada motor

1. **salud_negocios** [OK] — 1 procesos en fallo de 175 revisados en 16 negocios
2. **directores** [OK] — 0 directores sin actualizar a tiempo; 0 sin archivo de estado
3. **ordenes** [OK] — 0 órdenes pendientes, 0 sin respuesta; 1 negocios con ordenes.json
4. **cola** [OK] — 46 puntos: 1 a_medias, 2 en_curso, 1 espera, 42 hecho
5. **cola_por_negocio** [OK] — 0 negocios sin punto propio en la cola; más cargados: Equity Intrinsic (3), RealTribu (3), SportEVLab (3)
6. **autorizaciones** [OK] — 301 autorizaciones numeradas y 137 líneas «También»; 6 nuevas desde la última vuelta
7. **propuestas_respaldo** [OK] — 1 propuestas pendientes de revisión de 32 guardadas
8. **registro_actividad** [OK] — 313 líneas en el registro (22 fechadas hoy, 104 sin fecha); media 52.2/día; 0 negocios sin mención
9. **fallos_repetidos** [OK] — 0 procesos con 3+ fallos seguidos en 16 repos
10. **duracion_workflows** [OK] — 4 procesos más lentos de lo normal de 137 medidos
11. **commits_negocio** [OK] — 1396 commits en 7 días; 0 negocios sin cambios
12. **pr_abiertas** [OK] — 50 pull requests abiertas, 48 con más de 3 días
13. **issues** [OK] — 1 issues abiertas en 16 repos, 0 nuevas
14. **telegram_ruido** [OK] — 0 avisos leídos en 375 estados; 0 repetidos 3+ veces; 77 envíos en 24 h
15. **secretos_faltantes** [OK] — 72 nombres de secretos distintos en uso; 195 usos de secretos que constan como pendientes en autorizaciones.md
16. **kits** [OK] — 16 de 16 negocios con kit; 0 sin kit; 0 con menos de 4 plataformas preparadas
17. **publicar_redes** [OK] — publicar_redes: auto_con_veto ×15, pedir_permiso ×1
18. **idiomas_webs** [OK] — 16 de 16 repos con inglés y español detectados
20. **aprendizaje** [OK] — 19 motores con memoria; primeros en prioridad: Equity Intrinsic, DAZMOND, DAZ Performance

## Avisos activos

- Equity Intrinsic: el proceso «Revisión automática de datos y cálculos» ha fallado en su última vuelta.
- LinguaTurbo: «Motores extra» vuelve a funcionar.
- Equity Intrinsic: «Mesa de las Leyendas (Legends Table)» vuelve a funcionar.
- Cola: el punto 32 lleva más de 7 día(s) «en curso»; conviene revisar que alguien lo siga.
- Cola: el punto 37 lleva más de 7 día(s) «en curso»; conviene revisar que alguien lo siga.
- Esperan tu sí 301 autorizaciones (la lista está en noche/autorizaciones.md). La más antigua lleva 7 días esperando.
- Hay 1 propuesta(s) de las IA de respaldo sin revisar por Claude; la más antigua tiene 9 días.
- DAZMOND: «Médico (mantenimiento cada hora) y mejora diaria» tarda 8.7 min y lo normal eran 4.2 min.
- DAZMOND: «Tienda cada hora (bot, diseños, productos y pedidos)» tarda 39.4 min y lo normal eran 10.4 min.
- DAZ Premium Fit: «Tienda cada hora (bot, diseños, productos y pedidos)» tarda 47.0 min y lo normal eran 12.3 min.
- DAZ Premium Fit: «Motor diario DPF» tarda 17.4 min y lo normal eran 11.5 min.
- Hay 48 pull request(s) abiertas desde hace más de 3 días (la más antigua: DAZMOND #1, 9 días).
- Se enviaron 77 avisos a Telegram en 24 h: es mucho ruido; hay que agruparlos.
- 1 negocios no tienen la regla «auto_con_veto» en publicar_redes: Aurora Alma.

## Lo que han aprendido

- autorizaciones: recuerda primera_vez (339) · peso 1.5 · aporta datos nuevos
- cola: recuerda desde (46) · peso 1.5 · aporta datos nuevos
- cola_por_negocio: todavía no recuerda nada · peso 0.35 · sin cambios recientes
- commits_negocio: recuerda ritmo_7d (16) · peso 1.5 · aporta datos nuevos
- directores: recuerda fechas (16) · peso 1.4 · sin cambios recientes
- duracion_workflows: recuerda tiempos (146) · peso 1.5 · aporta datos nuevos
- fallos_repetidos: recuerda desde (0) · peso 1.5 · aporta datos nuevos
- idiomas_webs: recuerda portadas (16) · peso 0.35 · sin cambios recientes
- informe_yarvis: todavía no recuerda nada · peso 1.5 · aporta datos nuevos
- issues: recuerda vistas (1) · peso 1.45 · sin cambios recientes
- kits: todavía no recuerda nada · peso 0.35 · sin cambios recientes
- ordenes: recuerda primera_vez (0) · peso 0.35 · sin cambios recientes
- pr_abiertas: todavía no recuerda nada · peso 1.5 · aporta datos nuevos
- propuestas_respaldo: todavía no recuerda nada · peso 1.5 · aporta datos nuevos
- publicar_redes: recuerda valores (16) · peso 1.4 · sin cambios recientes
- registro_actividad: recuerda media_diaria (1) · peso 1.5 · aporta datos nuevos
- salud_negocios: recuerda fallando (1), tasa_fallo (188) · peso 1.5 · aporta datos nuevos
- secretos_faltantes: recuerda por_sha (173) · peso 1.5 · aporta datos nuevos
- telegram_ruido: recuerda max_envios_24h (1) · peso 1.45 · sin cambios recientes
