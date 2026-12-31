from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .rules import ACHIEVEMENTS
from .services import sync

@login_required
def achievement_list(request):
    _, unlocked, state = sync(request.user)
    cards = [
        {
            "info": a,
            "date": unlocked.get(a.code),
            "value": min(state[a.metric], a.goal),
            "percent": int(min(state[a.metric] / a.goal, 1) * 100),
        }
        for a in ACHIEVEMENTS
    ]
    done = sorted((c for c in cards if c["date"]), key=lambda c: c["date"], reverse=True)
    locked = sorted((c for c in cards if not c["date"]), key=lambda c: c["percent"], reverse=True)

    return render(request, "achievements/list.html",
                   {
                       "cards": done+locked,
                       "done_count": len(done),
                       "total": len(cards),
                    })  