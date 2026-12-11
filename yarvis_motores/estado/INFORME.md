# Informe de YARVIS (motores de control)

Actualizado: 2026-12-11T22:09:24Z · generado por `yarvis_motores/ejecutar.py` · lectura solo de repositorios públicos.

**Motores en marcha esta vuelta:** 19 de los 19 anteriores funcionan; este informe es el motor 20 de 20.

## Qué mirar primero (por negocio)

| Negocio | Puntos | Procesos caídos | Director | PR | Issues | Commits 7 d | Redes |
|---|---|---|---|---|---|---|---|
| LinguaTurbo | 14.5 | 1 | al día | 0 | 1 | 100+ | auto_con_veto |
| Study Analytic | 12.1 | 0 | al día | 3 | 0 | 100+ | auto_con_veto |
| Equity Intrinsic | 11.9 | 1 | al día | 1 | 0 | 100+ | auto_con_veto |
| DAZ Performance | 10.8 | 0 | al día | 3 | 0 | 100+ | auto_con_veto |
| RealTribu | 10.6 | 0 | al día | 13 | 0 | 72 | auto_con_veto |
| SportEVLab | 10.6 | 0 | al día | 9 | 0 | 100+ | auto_con_veto |
| SingVoz | 9.3 | 0 | al día | 4 | 0 | 100+ | auto_con_veto |
| Promozia | 9.3 | 0 | al día | 9 | 0 | 100+ | auto_con_veto |
| Aurora Alma | 9.3 | 0 | al día | 2 | 0 | 35 | pedir_permiso |
| DAZMOND | 8.0 | 0 | al día | 1 | 0 | 100+ | auto_con_veto |
| DAZ Premium Fit | 6.9 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| Valmont | 6.9 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| Nexus Terminal | 6.7 | 0 | al día | 1 | 0 | 100+ | auto_con_veto |
| VisaGlobo | 6.7 | 0 | al día | 0 | 0 | 100+ | auto_con_veto |
| LotoPulse | 6.7 | 0 | al día | 2 | 0 | 100+ | auto_con_veto |
| NichoPro | 4.1 | 0 | al día | 0 | 0 | 79 | auto_con_veto |

## Lo que cuenta cada motor

1. **salud_negocios** [OK] — 2 procesos en fallo de 151 revisados en 16 negocios
2. **directores** [OK] — 0 directores sin actualizar a tiempo; 0 sin archivo de estado
3. **ordenes** [OK] — 0 órdenes pendientes, 0 sin respuesta; 1 negocios con ordenes.json
4. **cola** [OK] — 46 puntos: 4 a_medias, 2 en_curso, 1 espera, 38 hecho, 1 pendiente
5. **cola_por_negocio** [OK] — 0 negocios sin punto propio en la cola; más cargados: Equity Intrinsic (7), RealTribu (7), LinguaTurbo (7)
6. **autorizaciones** [OK] — 214 autorizaciones numeradas y 135 líneas «También»; 0 nuevas desde la última vuelta
7. **propuestas_respaldo** [OK] — 13 propuestas pendientes de revisión de 18 guardadas
8. **registro_actividad** [OK] — 271 líneas en el registro (0 fechadas hoy, 104 sin fecha); media 83.5/día; 0 negocios sin mención
9. **fallos_repetidos** [OK] — 1 procesos con 3+ fallos seguidos en 16 repos
10. **duracion_workflows** [OK] — 4 procesos más lentos de lo normal de 135 medidos
11. **commits_negocio** [OK] — 1486 commits en 7 días; 0 negocios sin cambios
12. **pr_abiertas** [OK] — 48 pull requests abiertas, 36 con más de 3 días
13. **issues** [OK] — 1 issues abiertas en 16 repos, 0 nuevas
14. **telegram_ruido** [OK] — 0 avisos leídos en 314 estados; 0 repetidos 3+ veces; 122 envíos en 24 h
15. **secretos_faltantes** [OK] — 72 nombres de secretos distintos en uso; 178 usos de secretos que constan como pendientes en autorizaciones.md
16. **kits** [OK] — 16 de 16 negocios con kit; 0 sin kit; 0 con menos de 4 plataformas preparadas
17. **publicar_redes** [OK] — publicar_redes: auto_con_veto ×15, pedir_permiso ×1
18. **idiomas_webs** [OK] — 16 de 16 repos con inglés y español detectados
20. **aprendizaje** [OK] — 19 motores con memoria; primeros en prioridad: LinguaTurbo, Study Analytic, Equity Intrinsic

## Avisos activos

- LinguaTurbo: el proceso «Motores extra» ha fallado en su última vuelta.
- DAZMOND: «Tienda cada hora (bot, diseños, productos y pedidos)» vuelve a funcionar.
- Cola: el punto 32 lleva más de 2 día(s) «en curso»; conviene revisar que alguien lo siga.
- Cola: el punto 37 lleva más de 2 día(s) «en curso»; conviene revisar que alguien lo siga.
- Esperan tu sí 214 autorizaciones (la lista está en noche/autorizaciones.md). La más antigua lleva 2 días esperando.
- Hay 13 propuesta(s) de las IA de respaldo sin revisar por Claude; la más antigua tiene 4 días.
- LinguaTurbo: «Motores extra» lleva 7 fallos seguidos.
- DAZ Premium Fit: «Publicar en redes (Facebook, Instagram, Threads y TikTok)» tarda 3.1 min y lo normal eran 0.6 min.
- DAZ Performance: «DAZ Guardián (revisa, repara y relanza motores cada 2 horas)» tarda 2.9 min y lo normal eran 0.3 min.
- Valmont: «Academia (copia de Shopify, cobros, ventas y web)» tarda 2.1 min y lo normal eran 1.0 min.
- Study Analytic: «Motor diario» tarda 12.1 min y lo normal eran 4.0 min.
- Hay 36 pull request(s) abiertas desde hace más de 3 días (la más antigua: DAZMOND #1, 5 días).
- Se enviaron 122 avisos a Telegram en 24 h: es mucho ruido; hay que agruparlos.
- 1 negocios no tienen la regla «auto_con_veto» en publicar_redes: Aurora Alma.

## Fallos que se repiten

- LinguaTurbo: «Motores extra» (7 seguidos)

## Lo que han aprendido

- autorizaciones: recuerda primera_vez (293) · peso 1.3 · aporta datos nuevos
- cola: recuerda desde (46) · peso 1.3 · aporta datos nuevos
- cola_por_negocio: todavía no recuerda nada · peso 0.7 · sin cambios recientes
- commits_negocio: recuerda ritmo_7d (16) · peso 1.3 · aporta datos nuevos
- directores: recuerda fechas (16) · peso 1.3 · aporta datos nuevos
- duracion_workflows: recuerda tiempos (141) · peso 1.5 · aporta datos nuevos
- fallos_repetidos: recuerda desde (1) · peso 1.3 · aporta datos nuevos
- idiomas_webs: recuerda portadas (16) · peso 0.7 · sin cambios recientes
- informe_yarvis: todavía no recuerda nada · peso 1.5 · aporta datos nuevos
- issues: recuerda vistas (1) · peso 1.3 · aporta datos nuevos
- kits: todavía no recuerda nada · peso 0.7 · sin cambios recientes
- ordenes: recuerda primera_vez (0) · peso 0.7 · sin cambios recientes
- pr_abiertas: todavía no recuerda nada · peso 1.3 · aporta datos nuevos
- propuestas_respaldo: todavía no recuerda nada · peso 1.3 · aporta datos nuevos
- publicar_redes: recuerda valores (16) · peso 1.3 · aporta datos nuevos
- registro_actividad: recuerda media_diaria (1) · peso 1.45 · aporta datos nuevos
- salud_negocios: recuerda fallando (2), tasa_fallo (158) · peso 1.3 · aporta datos nuevos
- secretos_faltantes: recuerda por_sha (153) · peso 1.5 · aporta datos nuevos
- telegram_ruido: recuerda max_envios_24h (1) · peso 1.15 · aporta datos nuevos
