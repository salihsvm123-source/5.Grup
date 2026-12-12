with siparis as (
    select
        siparis_id,
        siparis_tarihi,
        sehir,
        bolge,
        satis_kanali,
        kategori,
        urun_adi,
        miktar,
        birim_fiyat,
        indirim_orani,
        net_kar
    from {{ ref('satislar') }}
),

esik as (
    select median(net_kar) as medyan_kar from siparis
)

select
    s.siparis_id,
    s.kategori,
    s.urun_adi,
    s.satis_kanali,
    s.sehir,
    s.bolge,
    s.miktar,
    s.birim_fiyat,
    s.indirim_orani,
    month(s.siparis_tarihi)                                            as ay,
    case when dayofweek(s.siparis_tarihi) in (0, 6) then 1 else 0 end  as hafta_sonu,
    h.ortalama_sicaklik,
    h.yagis_miktari,
    case when s.net_kar > e.medyan_kar then 1 else 0 end               as yuksek_karli
from siparis s
cross join esik e
left join {{ ref('stg_hava_durumu') }} h
    on s.siparis_tarihi = h.tarih
   and strip_accents(upper(trim(s.sehir))) = strip_accents(h.sehir)
