"""Which fabric each part of an atlas is, for the fabric lighting.

One letter for each of the 8x8 cells of an atlas. Atelier.java reads the same letters.
A recipe may correct a material by name: "surfaces": {"cloth": "velvet"}.
"""
NAMES=dict(linen='.',satin='s',velvet='v',silk='t',hair='h',metal='m',pearl='p',gem='g',skin='k',face='f',fur='u',sheer='o',lacquer='l',night='c')
KINDS={k:v for v,ks in dict(
    linen='cp_chant_vine cp_flounce_vine cp_net_vine cp_edging_vine cp_hem_vine lace linen vv_scroll vv_snow vv_fan rose_fan rose_petal em_lace em_fan ac_stripe ac_blouse ac_crepe ac_ruffle ac_ivory ac_rope ac_fan rc_straw rc_bloom rc_fan at_petal at_lace_vine at_art_fan at_wrap_vine at_art_panel_vine at_trim_vine an_scalp nd_wool nd_lace_vine nd_briar_vine nd_band nd_key_vine md_tweed md_knit md_eyelet_vine md_flora md_lace_vine ct_check ct_suede sn_hound sn_felt sn_tartan sn_stitch sn_petal_vine sn_scarf_vine sn_crushed',
    satin='sn_ombre sn_fringe_vine sn_crumple cp_sprigs_vine cp_brocade_vine cp_fringe_vine cp_wing_vine zp_mask_vine zp_lozenge_vine satin rose_silk em_satin sky_lining ac_ribbon rc_satin rc_corset rc_cloth sv_flounce sv_wrap at_cloth at_damask_vine at_vine ob_taffeta ob_silk ob_train ob_slip nd_stripe nd_pinstripe nd_damask_vine nd_ogee_vine vq_lattice_vine md_twill md_satin md_bead',
    velvet='velvet em_jade sky_velvet sky_glove ac_band sv_glove nd_velvet',
    silk='silk brocade vv_damask rose_skirt rose_corset em_shawl ac_skirt sv_deep at_art_bodice ob_lining ob_ruche nd_damask nd_briar',
    hair='hair vv_blonde pe_hair sv_hair ac_hair rc_hair at_hair sky_brush an_wave an_curl st_hair tr_hair',
    metal='sn_ring_vine sn_arch_vine cp_stars_vine cp_veins_vine gold silver rc_silver rc_vine sv_metal sv_leaf at_metal at_plate md_chain nd_guipure_vine nd_scroll_vine nd_crest_vine nd_orphrey vq_thorn_vine vq_wing_vine vq_band vq_device_vine',
    pearl='pearl cp_beading_vine',gem='sn_crystal_vine gem md_net_vine sky_gem rc_crystal at_gem ob_gem',skin='skin an_skin',
    face='pe_face pe_blink sv_face sv_blink at_face at_blink an_face an_blink',
    fur='fur vv_ermine at_feather_vine nd_fur nd_tuft_vine',sheer='organza rose_veil sky_mist sky_fan rc_tulle rc_glove',
    lacquer='sv_comb sv_lacquer at_leather ob_leather',night='sky_cosmos sky_midnight').items() for k in ks.split()}
def letters(materials,named=None):
    named=named or {}
    if named.keys()-materials.keys():raise ValueError('Surface for an unknown material')
    side=next(i for i in (1,2,4,8) if i*i>=len(materials))
    grid=[['.']*8 for _ in range(8)];n=8//side
    for i,(name,spec) in enumerate(materials.items()):
        cells=spec.get('cells')
        for y in range(n):
            for x in range(n):
                kind=spec['kind']
                if cells and n>1:kind=cells[min(2*(2*y//n)+2*x//n,len(cells)-1)]['kind']
                if name not in named and kind not in KINDS:raise ValueError('Name the fabric of '+kind+' in surfaces.py')
                grid[i//side*n+y][i%side*n+x]=NAMES[named.get(name) or KINDS[kind]]
    return ''.join(''.join(r) for r in grid)
