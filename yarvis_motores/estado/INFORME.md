# Informe de YARVIS (motores de control)

Actualizado: 2026-12-18T14:05:09Z · generado por `yarvis_motores/ejecutar.py` · lectura solo de repositorios públicos.

**Motores en marcha esta vuelta:** 19 de los 19 anteriores funcionan; este informe es el motor 20 de 20.

## Qué mirar primero (por negocio)

| Negocio | Puntos | Procesos caídos | Director | PR | Issues | Commits 7 d | Redes |
|---|---|---|---|---|---|---|---|
| Equity Intrinsic | 16.5 | 2 | al día | 1 | 0 | 100+ | auto_con_veto |
| RealTribu | 12.0 | 0 | al día | 13 | 0 | 62 | auto_con_veto |
| SingVoz | 12.0 | 0 | al día | 4 | 0 | 100+ | auto_con_veto |
| Study Analytic | 12.0 | 0 | al día | 3 | 0 | 89 | auto_con_veto |
| Promozia | 12.0 | 0 | al día | 10 | 0 | 100+ | auto_con_veto |
| LotoPulse | 12.0 | 0 | al día | 2 | 0 | 100+ | auto_con_veto |
| DAZ Performance | 10.5 | 0 | al día | 4 | 0 | 100+ | auto_con_veto |
| SportEVLab | 10.5 | 0 | al día | 9 | 0 | 100+ | auto_con_veto |
| Aurora Alma | 10.0 | 0 | al día | 2 | 0 | 31 | pedir_permiso |
| DAZMOND | 9.0 | 0 | al día | 2 | 0 | 100+ | auto_con_veto |
| DAZ Premium Fit | 9.0 | 0 | al día | 1 | 0 | 100+ | auto_con_veto |
| Nexus Terminal | 9.0 | 0 | al día | 1 | 0 | 100+ | auto_con_veto |
| NichoPro | 9.0 | 0 | al día | 0 | 0 | 91 | auto_con_veto |
| LinguaTurbo | 8.6 | 0 | al día | 1 | 1 | 100+ | auto_con_veto |
| Valmont | 7.5 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| VisaGlobo | 6.0 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |

## Lo que cuenta cada motor

1. **salud_negocios** [OK] — 2 procesos en fallo de 166 revisados en 16 negocios
2. **directores** [OK] — 0 directores sin actualizar a tiempo; 0 sin archivo de estado
3. **ordenes** [OK] — 0 órdenes pendientes, 0 sin respuesta; 1 negocios con ordenes.json
4. **cola** [OK] — 46 puntos: 2 a_medias, 4 en_curso, 1 espera, 39 hecho
5. **cola_por_negocio** [OK] — 0 negocios sin punto propio en la cola; más cargados: Study Analytic (4), LinguaTurbo (4), VisaGlobo (4)
6. **autorizaciones** [OK] — 320 autorizaciones numeradas y 166 líneas «También»; 27 nuevas desde la última vuelta
7. **propuestas_respaldo** [OK] — 16 propuestas pendientes de revisión de 48 guardadas
8. **registro_actividad** [OK] — 384 líneas en el registro (35 fechadas hoy, 104 sin fecha); media 46.7/día; 0 negocios sin mención
9. **fallos_repetidos** [OK] — 0 procesos con 3+ fallos seguidos en 16 repos
10. **duracion_workflows** [OK] — 4 procesos más lentos de lo normal de 147 medidos
11. **commits_negocio** [OK] — 1473 commits en 7 días; 0 negocios sin cambios
12. **pr_abiertas** [OK] — 53 pull requests abiertas, 47 con más de 3 días
13. **issues** [OK] — 1 issues abiertas en 16 repos, 0 nuevas
14. **telegram_ruido** [OK] — 0 avisos leídos en 414 estados; 0 repetidos 3+ veces; 83 envíos en 24 h
15. **secretos_faltantes** [OK] — 73 nombres de secretos distintos en uso; 210 usos de secretos que constan como pendientes en autorizaciones.md
16. **kits** [OK] — 16 de 16 negocios con kit; 0 sin kit; 0 con menos de 4 plataformas preparadas
17. **publicar_redes** [OK] — publicar_redes: auto_con_veto ×15, pedir_permiso ×1
18. **idiomas_webs** [OK] — 16 de 16 repos con inglés y español detectados
20. **aprendizaje** [OK] — 19 motores con memoria; primeros en prioridad: Equity Intrinsic, RealTribu, SingVoz

## Avisos activos

- Cola: el punto 32 lleva más de 9 día(s) «en curso»; conviene revisar que alguien lo siga.
- Cola: el punto 37 lleva más de 9 día(s) «en curso»; conviene revisar que alguien lo siga.
- Esperan tu sí 320 autorizaciones (la lista está en noche/autorizaciones.md). La más antigua lleva 9 días esperando.
- Hay 16 propuesta(s) de las IA de respaldo sin revisar por Claude; la más antigua tiene 11 días.
- DAZ Premium Fit: «Publicar la web» tarda 1.9 min y lo normal eran 0.9 min.
- DAZ Premium Fit: «Motor diario DPF» tarda 31.0 min y lo normal eran 18.8 min.
- NichoPro: «Motores diarios» tarda 17.2 min y lo normal eran 3.0 min.
- LotoPulse: «Mejora diaria LotoPulse» tarda 1.4 min y lo normal eran 0.3 min.
- Hay 47 pull request(s) abiertas desde hace más de 3 días (la más antigua: DAZMOND #1, 11 días).
- Se enviaron 83 avisos a Telegram en 24 h: es mucho ruido; hay que agruparlos.
- 1 negocios no tienen la regla «auto_con_veto» en publicar_redes: Aurora Alma.

## Lo que han aprendido

- autorizaciones: recuerda primera_vez (387) · peso 1.5 · aporta datos nuevos
- cola: recuerda desde (46) · peso 1.5 · aporta datos nuevos
- cola_por_negocio: todavía no recuerda nada · peso 0.3 · sin cambios recientes
- commits_negocio: recuerda ritmo_7d (16) · peso 1.5 · aporta datos nuevos
- directores: recuerda fechas (16) · peso 1.0 · sin cambios recientes
- duracion_workflows: recuerda tiempos (167) · peso 1.5 · aporta datos nuevos
- fallos_repetidos: recuerda desde (0) · peso 1.5 · aporta datos nuevos
- idiomas_webs: recuerda portadas (16) · peso 0.3 · sin cambios recientes
- informe_yarvis: todavía no recuerda nada · peso 1.5 · aporta datos nuevos
- issues: recuerda vistas (1) · peso 1.05 · sin cambios recientes
- kits: todavía no recuerda nada · peso 0.3 · sin cambios recientes
- ordenes: recuerda primera_vez (0) · peso 0.3 · sin cambios recientes
- pr_abiertas: todavía no recuerda nada · peso 1.5 · aporta datos nuevos
- propuestas_respaldo: todavía no recuerda nada · peso 1.5 · aporta datos nuevos
- publicar_redes: recuerda valores (16) · peso 1.0 · sin cambios recientes
- registro_actividad: recuerda media_diaria (1) · peso 1.5 · aporta datos nuevos
- salud_negocios: recuerda fallando (2), tasa_fallo (194) · peso 1.5 · aporta datos nuevos
- secretos_faltantes: recuerda por_sha (179) · peso 1.5 · aporta datos nuevos
- telegram_ruido: recuerda max_envios_24h (1) · peso 1.05 · sin cambios recientes
