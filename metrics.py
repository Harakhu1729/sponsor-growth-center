"""All dashboard numbers computed from the LIVE database. The chatbot calls these same functions."""
import pandas as pd
import db, config

def _funnel_row(prospects, conv, props, signed, committed):
    f = lambda a, b: (a / b) if b else None
    r = dict(prospects=int(prospects), conversations=int(conv), proposals=int(props), signed=int(signed),
             committed_inr=float(committed), conv_rate=f(conv, prospects), proposal_rate=f(props, conv),
             close_rate=f(signed, props), signed_rate=f(signed, prospects))
    return {k: (None if v is None else (float(v) if isinstance(v, float) or hasattr(v, "dtype") else v)) for k, v in r.items()}

def funnel_by(dim):
    """dim: None | 'channel' | 'industry'.  Prospects/conversations from sponsors; proposals/signed from deals."""
    sp = db.q("select brand_id, industry, channel_first as channel, touched, conversation from sponsors")
    op = db.q("select o.opportunity_id, o.brand_id, o.ever_proposal, o.signed, o.confirmed_value_inr, s.industry, s.channel_first as channel "
              "from opportunity_latest o left join sponsors s on s.brand_id=o.brand_id")
    if dim is None:
        return _funnel_row(sp.touched.sum(), sp.conversation.sum(), op.ever_proposal.sum(), op.signed.sum(), op.confirmed_value_inr.sum())
    rows = []
    for k in sorted(sp[dim].dropna().unique()):
        a, b = sp[sp[dim] == k], op[op[dim] == k]
        r = _funnel_row(a.touched.sum(), a.conversation.sum(), b.ever_proposal.sum(), b.signed.sum(), b.confirmed_value_inr.sum())
        rows.append({dim: k, **r})
    return pd.DataFrame(rows)

def deal_stats():
    op = db.q("select o.*, s.first_touch_at as brand_first_touch_at from opportunity_latest o left join sponsors s on s.brand_id=o.brand_id")
    s = op[op.signed == 1]
    cyc = (pd.to_datetime(s.first_partner_confirmed_at) - pd.to_datetime(s.brand_first_touch_at)).dt.total_seconds() / 86400
    pipe = op[~op.stage.isin(["partner_confirmed", "lost", "withdrawn"])]
    return dict(
        median_deal_inr=float(s.confirmed_value_inr.median()) if len(s) else None,
        mean_deal_inr=float(s.confirmed_value_inr.mean()) if len(s) else None,
        max_deal_inr=float(s.confirmed_value_inr.max()) if len(s) else None,
        median_cycle_days=float(cyc.median()) if cyc.notna().any() else None,
        open_pipeline_n=int(len(pipe)), open_pipeline_proposed_inr=float(pipe.proposed_value_inr.sum()),
        stage_counts=op.stage.value_counts().to_dict())

def reply_rate_by_channel(day=None):
    """Brands that replied within `day` days of their first outreach_sent / brands outreached, per channel."""
    day = day or config.val("threshold.s1.check_day", 5)
    it = db.q("select brand_id, channel, event_type, occurred_at from interactions where event_type in ('outreach_sent','replied')")
    it["t"] = pd.to_datetime(it.occurred_at)
    out = {}
    for ch, g in it.groupby("channel"):
        first = g[g.event_type == "outreach_sent"].groupby("brand_id").t.min()
        if first.empty:
            continue
        rep = g[g.event_type == "replied"].groupby("brand_id").t.min()
        ok = sum(1 for b, t0 in first.items() if b in rep.index and (rep[b] - t0).total_seconds() <= day * 86400)
        out[ch] = dict(brands_pitched=int(len(first)), replied_by_day=int(ok), rate=ok / len(first))
    # Overall = UNIQUE brands (a brand pitched on two channels counts once), not the sum of per-channel counts.
    first_all = it[it.event_type == "outreach_sent"].groupby("brand_id").t.min()
    rep_all = it[it.event_type == "replied"].groupby("brand_id").t.min()
    ok_all = sum(1 for b, t0 in first_all.items() if b in rep_all.index and (rep_all[b] - t0).total_seconds() <= day * 86400)
    return dict(by_channel=out, overall=(ok_all / len(first_all) if len(first_all) else None), day=day,
                brands_pitched=int(len(first_all)), replied_by_day=int(ok_all),
                definition="replies within %s days / unique brands pitched; a reply is any 'replied' event (includes not_interested and wrong_contact outcomes)" % day)

def cash_stats():
    """From the app-entered payments table. Returns None fields when there is no data."""
    p = db.q("select p.*, o.confirmed_value_inr, o.first_partner_confirmed_at from payments p left join opportunity_latest o on o.opportunity_id=p.opportunity_id")
    signed_n = int(db.q("select count(*) n from opportunity_latest where signed=1").n[0])
    committed = float(db.q("select coalesce(sum(confirmed_value_inr),0) c from opportunity_latest where signed=1").c[0])
    if p.empty:
        return dict(n=0, collected_inr=None, advance_share=None, median_days_to_cash=None, never_paid_share=None, committed_inr=committed)
    rec = p[p.status == "received"]
    adv = rec[rec.kind == "advance"].amount_inr.sum()
    days = (pd.to_datetime(rec.received_at, errors="coerce") - pd.to_datetime(rec.first_partner_confirmed_at, errors="coerce")).dt.total_seconds() / 86400
    never = p[p.status == "never_paid"].opportunity_id.nunique()
    return dict(n=len(p), collected_inr=float(rec.amount_inr.sum()), advance_share=(adv / committed if committed else None),
                median_days_to_cash=float(days.median()) if days.notna().any() else None,
                never_paid_share=(never / signed_n if signed_n else None), committed_inr=committed)

def _band(v, hi_good, green, red):
    if v is None: return "no data"
    if hi_good: return "green" if v >= green else ("red" if v < red else "amber")
    return "green" if v <= green else ("red" if v >= red else "amber")

def signals():
    """The 5 signals from metrics_spec.md; thresholds read from numbers.json (threshold.*). Statuses recompute on every edit."""
    f = funnel_by(None); d = deal_stats(); rr = reply_rate_by_channel(); c = cash_stats()
    T = config.val; tg = config.tag
    out = []
    out.append(dict(key="s1", label="Reply rate by day %s (brands pitched)" % rr["day"], value=rr["overall"], fmt="pct", direction="higher",
        green=T("threshold.s1.green_min"), red=T("threshold.s1.red_below"), tag=tg("threshold.s1.green_min"),
        status=_band(rr["overall"], True, T("threshold.s1.green_min"), T("threshold.s1.red_below")), detail=rr["by_channel"], definition=rr["definition"],
        action_red="Drop the channel; move to introductions"))
    out.append(dict(key="s2", label="Proposal to signed", value=f["close_rate"], fmt="pct", direction="higher",
        green=T("threshold.s2.green_min"), red=T("threshold.s2.red_below"), tag=tg("threshold.s2.green_min"),
        status=_band(f["close_rate"], True, T("threshold.s2.green_min"), T("threshold.s2.red_below")), action_red="Reprice packages; tighten pitch"))
    cy = d["median_cycle_days"]
    out.append(dict(key="s3", label="Median days first touch to signed", value=cy, fmt="days", direction="lower",
        green=T("threshold.s3.green_max_days"), red=T("threshold.s3.red_min_days"), tag=tg("threshold.s3.green_max_days"),
        status=_band(cy, False, T("threshold.s3.green_max_days"), T("threshold.s3.red_min_days")), action_red="Pull the sales window forward; escalate to seniors"))
    out.append(dict(key="s4", label="Advance at signing (advance / committed)", value=c["advance_share"], fmt="pct", direction="higher",
        green=T("threshold.s4.green_min"), red=T("threshold.s4.red_below"), tag=tg("threshold.s4.green_min"),
        status=_band(c["advance_share"], True, T("threshold.s4.green_min"), T("threshold.s4.red_below")), action_red="No signing without advance; cash before banners",
        benchmark="survey advance asked %s" % config.group("survey.advance_asked.")))
    days, never = c["median_days_to_cash"], c["never_paid_share"]
    if days is None and never is None: st5 = "no data"
    else:
        gd, rd, gn, rn = T("threshold.s5.green_max_days"), T("threshold.s5.red_min_days"), T("threshold.s5.green_max_never_paid"), T("threshold.s5.red_above_never_paid")
        if (days is not None and days >= rd) or (never is not None and never > rn): st5 = "red"
        elif (days is None or days <= gd) and (never is None or never <= gn): st5 = "green"
        else: st5 = "amber"
    out.append(dict(key="s5", label="Cash timing and non-payment (median days signed to cash)", value=days, fmt="days", direction="lower",
        green=T("threshold.s5.green_max_days"), red=T("threshold.s5.red_min_days"), tag=tg("threshold.s5.green_max_days"), status=st5,
        extra=f"never paid: {never if never is None else format(never, '.1%')}", action_red="Hold deliverables until advance lands",
        benchmark="survey days signed to cash %s; never paid %s" % (config.group("survey.days_signed_to_cash."), config.group("survey.never_paid."))))
    return out

def campaign_table():
    return db.q("""select c.sponsor_campaign_id, c.campaign_name, c.channel, c.status,
        (select count(*) from sponsors s where s.channel_first=c.channel) as prospects_in_channel,
        (select count(*) from opportunity_latest o where o.sponsor_campaign_id=c.sponsor_campaign_id) as opps,
        (select coalesce(sum(o.signed),0) from opportunity_latest o where o.sponsor_campaign_id=c.sponsor_campaign_id) as signed,
        (select coalesce(sum(o.confirmed_value_inr),0) from opportunity_latest o where o.sponsor_campaign_id=c.sponsor_campaign_id) as committed_inr
        from campaigns c order by c.sponsor_campaign_id""")

def snapshot():
    """Everything in one dict: used by the chatbot's get_dashboard_metrics tool."""
    return dict(funnel=funnel_by(None), by_channel=funnel_by("channel").to_dict("records"),
                by_industry=funnel_by("industry").to_dict("records"), deals=deal_stats(),
                signals=[{k: v for k, v in s.items() if k in ("key", "label", "value", "status", "green", "red", "tag", "detail", "extra", "definition")} for s in signals()],
                targets=dict(floor_inr=config.val("target.floor_inr"), base_target_inr=config.val("base.committed_inr"),
                             stretch_target_inr=config.val("stretch.committed_inr"),
                             base_signed=config.val("base.signed"), stretch_signed=config.val("stretch.signed")),
                bets=config.val("bets", []),
                cash=cash_stats(), reply_rate_by_channel=reply_rate_by_channel(),
                cash_note="2025 dataset has no payment fields; confirmed_value_inr is a reported commitment. Cash comes only from the app-entered payments table.",
                numbers_source=config.load()["source"])
