"""AFK Journey Settings Module."""

from enum import StrEnum
from typing import Annotated

from adb_auto_player.models.pydantic import TaskListSettings, TomlSettings
from pydantic import BaseModel, Field
from pydantic.json_schema import SkipJsonSchema

from .heroes import HeroesEnum

# Type constraints
PositiveInt = Annotated[int, Field(ge=1, le=999)]
FormationsInt = Annotated[int, Field(ge=1, le=10)]


# Enums
class TowerEnum(StrEnum):
    """All faction towers."""

    Lightbearer = "Lightbearer"
    Wilder = "Wilder"
    Graveborn = "Graveborn"
    Mauler = "Mauler"


class RavagedRealmSquadEnum(StrEnum):
    """All Ravaged Realm squads (towers plus the Heroic squad)."""

    Lightbearer = "Lightbearer"
    Wilder = "Wilder"
    Graveborn = "Graveborn"
    Mauler = "Mauler"
    Heroic = "Heroic"


class OCREngine(StrEnum):
    """OCR engine selection for popup text recognition."""

    Tesseract = "Tesseract"
    RapidOCR = "RapidOCR"


class OpponentPosition(StrEnum):
    """Which opponent card to select in Supreme Arena."""

    Left = "Left"
    Middle = "Middle"
    Right = "Right"


class HomesteadCraftStopCondition(StrEnum):
    """When to stop crafting in the Homestead Orders Helper."""

    ITEM_COUNT = "Item Count"
    STAMINA_CONSUMED = "Stamina Consumed"


# Models
class GeneralSettings(BaseModel):
    """General Settings model."""

    assist_limit: PositiveInt = Field(
        default=20, alias="Assist Limit", title="Assist Limit"
    )
    ocr_engine: OCREngine = Field(
        default=OCREngine.Tesseract,
        alias="OCR Engine",
        title="OCR Engine",
    )
    excluded_heroes: list[HeroesEnum] = Field(
        default_factory=list,
        title="Exclude Heroes",
        alias="Exclude Heroes",
        json_schema_extra={
            "formType": "AlnumGroupedCheckboxArray",
        },
    )


class CommonBattleModeSettings(BaseModel):
    """Common Settings shared across battle modes."""

    attempts: PositiveInt = Field(default=5, alias="Attempts", title="Attempts")
    formations: FormationsInt = Field(
        default=10, alias="Formations", title="Formations"
    )
    use_suggested_formations: bool = Field(
        default=True,
        alias="Suggested Formations",
        title="Suggested Formations",
    )
    use_current_formation_before_suggested_formation: bool = Field(
        default=True,
        alias="Start with current Formation",
        title="Start with current Formation",
    )
    spend_gold: bool = Field(default=False, alias="Spend Gold", title="Spend Gold")


class BattleAllowsManualSettings(CommonBattleModeSettings):
    """Battle modes that allow manual battles."""

    skip_manual_formations: bool = Field(
        default=False,
        alias="Skip Manual Formations",
        title="Skip Manual Formations",
    )
    run_manual_formations_last: bool = Field(
        default=True, alias="Run Manual Formations Last"
    )


class AFKStagesSettings(BattleAllowsManualSettings):
    """AFK Stages Settings model."""

    pass


DEFAULT_TOWERS = list(TowerEnum.__members__.values())


class RavagedRealmSettings(BaseModel):
    """Ravaged Realm Settings model."""

    squads: list[RavagedRealmSquadEnum] = Field(
        default_factory=lambda: list(RavagedRealmSquadEnum.__members__.values()),
        alias="Squads",
        title="Squads",
        json_schema_extra={
            "formType": "ImageCheckboxArray",
            "assetPath": "AFKJourney/Towers",
        },
    )
    attempts: PositiveInt = Field(default=5, alias="Attempts", title="Attempts")
    use_suggested_formations: bool = Field(
        default=True,
        alias="Suggested Formations",
        title="Suggested Formations",
    )
    spend_gold: bool = Field(default=False, alias="Spend Gold", title="Spend Gold")


class DurasTrialsSettings(BattleAllowsManualSettings):
    """Dura's Trials Settings model."""

    pass


class UnionCampaignSettings(BattleAllowsManualSettings):
    """Union Campaign Settings model."""

    # Union Campaign has no paid attempts: hide the option from the UI and the
    # saved TOML, but keep the attribute (always False) for the shared battle
    # logic. No alias, so a stray "Spend Gold" key in the TOML is ignored.
    spend_gold: SkipJsonSchema[bool] = Field(default=False, exclude=True)


class LegendTrialsSettings(BattleAllowsManualSettings):
    """Legend Trials Settings model."""

    towers: list[TowerEnum] = Field(
        default_factory=lambda: DEFAULT_TOWERS,
        alias="Towers",
        title="Towers",
        json_schema_extra={
            "formType": "ImageCheckboxArray",
            "assetPath": "AFKJourney/Towers",
        },
    )


class ArcaneLabyrinthSettings(BaseModel):
    """Arcane Labyrinth Settings model."""

    difficulty: int = Field(
        ge=1, le=15, default=13, alias="Difficulty", title="Difficulty"
    )
    key_quota: int = Field(
        ge=1, le=9999, default=2700, alias="Key Quota", title="Key Quota"
    )


class DreamRealmSettings(BaseModel):
    """Dream Realm Settings model."""

    spend_gold: bool = Field(default=False, alias="Spend Gold", title="Spend Gold")


class GuildManagerScanSettings(BaseModel):
    """Guild Manager Scan Settings model."""

    guild_members_api_url: str = Field(
        default="",
        alias="Guild Members API URL",
        title="Guild Members API URL",
        description=(
            "REST API URL returning a Supabase guild state JSON "
            "(https://<project>.supabase.co/rest/v1/guild_states). "
            "Get your API URL from the Guild Manager webapp."
        ),
        json_schema_extra={
            "link": "https://afkj-guildmanager.vercel.app/",
        },
    )
    days_to_scan: int = Field(
        default=3,
        ge=1,
        le=3,
        alias="Days to Scan",
        title="Days to Scan",
        description="Number of past days to scan (1 to 3 days ago).",
    )
    scan_supreme_arena: bool = Field(
        default=False,
        alias="Scan Supreme Arena",
        title="Scan Supreme Arena",
        description="Scan Supreme Arena rankings on Mondays and Tuesdays.",
    )
    scan_guild_activeness: bool = Field(
        default=False,
        alias="Scan Guild Activeness",
        title="Scan Guild Activeness",
        description=(
            "Scan Guild member activeness scores and save to guild_activeness.json."
        ),
    )
    scan_afk_stages_rankings: bool = Field(
        default=False,
        alias="Scan AFK Stages Rankings",
        title="Scan AFK Stages Rankings",
        description=(
            "Scan Season AFK Stage Phase Rankings for guild members and save to "
            "afk_stages_rankings.json."
        ),
    )
    afk_stages_phases_to_scan: int = Field(
        default=1,
        ge=1,
        le=3,
        alias="AFK Stage Phases to Scan",
        title="AFK Stage Phases to Scan",
        description=(
            "Scan Season AFK Stage rankings from Phase 1 up to this phase number. "
            "E.g. 2 scans both Phase 1 and Phase 2."
        ),
    )
    ignore_day_restrictions: bool = Field(
        default=False,
        alias="Ignore Day Restrictions",
        title="Ignore Day Restrictions",
        description=(
            "Run all enabled scans regardless of the day of week. "
            "Use for testing only — normally SA runs Mon/Tue, "
            "Activeness and Chest run on Sunday."
        ),
    )
    scan_dr_today_on_sunday: bool = Field(
        default=False,
        alias="Scan DR Today on Sunday",
        title="Scan DR Today on Sunday",
        description=(
            "On Sundays, also scan today's Dream Realm rankings "
            "(current day tab) in addition to past days."
        ),
    )
    use_qwen2vl: bool = Field(
        default=False,
        alias="Use Qwen2-VL (GPU)",
        title="Use Qwen2-VL (GPU)",
        description=(
            "High-precision name extraction using Qwen2-VL-2B. Requires a "
            "CUDA-capable GPU and an internet connection. "
            "WARNING: first-time setup will download ~2.2 GB of data "
            "(PyTorch + model weights). "
            "After enabling this, also check 'Confirm Qwen2-VL Download' to proceed."
        ),
    )
    confirm_qwen2vl_download: bool = Field(
        default=False,
        alias="Confirm Qwen2-VL Download (~2.2 GB)",
        title="Confirm Qwen2-VL Download (~2.2 GB)",
        description=(
            "Check this box to confirm you have read the warning above and "
            "agree to download approximately 2.2 GB of data on the next scan run. "
            "Has no effect if 'Use Qwen2-VL (GPU)' is disabled or already installed."
        ),
    )
    debug_ocr: bool = Field(
        default=False,
        alias="Debug OCR Output",
        title="Debug OCR Output",
        description=(
            "Write raw OCR detection data to Settings/data/ocr_debug.json after "
            "each scan. Enable this if names are missing or misread and share the "
            "file for troubleshooting. Has no effect on scan results."
        ),
    )


class DailiesSettings(BaseModel):
    """Dailies Settings model."""

    claim_daily_rewards: bool = Field(
        default=True, alias="Claim Daily Rewards", title="Claim Daily Rewards"
    )
    emporium: bool = Field(default=True, alias="Mystical House", title="Mystical House")
    single_pull: bool = Field(default=False, alias="Single Pull")
    dream_realm: bool = Field(default=True, alias="Dream Realm", title="Dream Realm")
    arena_battle: bool = Field(default=False, alias="Arena Battle")
    hamburger: bool = Field(
        default=True,
        alias="Claim Friend/Mail/Quest Rewards",
        title="Claim Friend/Mail/Quest Rewards",
    )
    raise_affinity: bool = Field(
        default=True, alias="Collect Affinity", title="Collect Affinity"
    )
    duras_trials: bool = Field(
        default=True, alias="Run Dura's Trials", title="Run Dura's Trials"
    )
    legend_trials: bool = Field(
        default=True, alias="Run Legend Trials", title="Run Legend Trials"
    )
    afk_stages: bool = Field(default=True, alias="AFK Stages", title="AFK Stages")
    buy_discount_affinity: bool = Field(default=True, alias="Buy Discount Affinity")
    buy_all_affinity: bool = Field(default=False, alias="Buy All Affinity")
    buy_essences: bool = Field(default=False, alias="Buy Temporal Essences")
    essence_buy_count: int = Field(default=1, ge=1, le=4, alias="Essence Buy Count")


class ClaimAFKRewardsSettings(BaseModel):
    claim_stage_rewards: bool = Field(default=False, alias="Claim Stage Rewards")


class HomesteadSettings(BaseModel):
    """Homestead Settings model."""

    craft_stop_condition: HomesteadCraftStopCondition = Field(
        default=HomesteadCraftStopCondition.ITEM_COUNT,
        alias="Craft Stop Condition",
        title="Craft Stop Condition",
        description=(
            "Stop crafting after a fixed number of items, or once Stamina "
            "drops to a target value."
        ),
    )
    craft_item_limit: PositiveInt = Field(
        default=80,
        alias="Craft Item Limit",
        title="Craft Item Limit",
    )
    craft_stamina_target: Annotated[int, Field(ge=0, le=50000)] = Field(
        default=4000,
        alias="Craft Stamina Target",
        title="Craft Stamina Target",
        description="Stop crafting once Stamina drops to or below this value.",
    )


class TitanReaverProxyBattlesSettings(BaseModel):
    proxy_battle_limit: PositiveInt = Field(
        default=50,
        alias="Titan Reaver Proxy Battle Limit",
        title="Titan Reaver Proxy Battle Limit",
    )


class SupremeArenaSettings(BaseModel):
    """Supreme Arena Settings model."""

    attempts: PositiveInt = Field(default=5, alias="Attempts", title="Attempts")
    opponent_position: OpponentPosition = Field(
        default=OpponentPosition.Left,
        alias="Opponent Position",
        title="Opponent Position",
        description="Which opponent card to select: Left (weakest), Middle, or Right.",
    )


class Settings(TomlSettings):
    """Settings model."""

    general: GeneralSettings = Field(
        default_factory=GeneralSettings, alias="General", title="General"
    )
    dailies: DailiesSettings = Field(
        default_factory=DailiesSettings, alias="Dailies", title="Dailies"
    )
    afk_stages: AFKStagesSettings = Field(
        default_factory=AFKStagesSettings, alias="AFK Stages", title="AFK Stages"
    )
    ravaged_realm: RavagedRealmSettings = Field(
        default_factory=RavagedRealmSettings,
        alias="Ravaged Realm",
        title="Ravaged Realm",
    )
    duras_trials: DurasTrialsSettings = Field(
        default_factory=DurasTrialsSettings,
        alias="Dura's Trials",
        title="Dura's Trials",
    )
    union_campaign: UnionCampaignSettings = Field(
        default_factory=UnionCampaignSettings,
        alias="Union Campaign",
        title="Union Campaign",
    )
    legend_trials: LegendTrialsSettings = Field(
        default_factory=LegendTrialsSettings,
        alias="Legend Trial",
        title="Legend Trial",
    )
    arcane_labyrinth: ArcaneLabyrinthSettings = Field(
        default_factory=ArcaneLabyrinthSettings,
        alias="Arcane Labyrinth",
        title="Arcane Labyrinth",
    )
    dream_realm: DreamRealmSettings = Field(
        default_factory=DreamRealmSettings,
        alias="Dream Realm",
        title="Dream Realm",
    )
    guild_manager_scan: GuildManagerScanSettings = Field(
        default_factory=GuildManagerScanSettings,
        alias="Guild Manager Scan",
        title="Guild Manager Scan",
    )
    homestead: HomesteadSettings = Field(
        default_factory=HomesteadSettings,
        alias="Homestead",
        title="Homestead",
    )
    claim_afk_rewards: ClaimAFKRewardsSettings = Field(
        default_factory=ClaimAFKRewardsSettings,
        alias="Claim AFK Rewards",
        title="Claim AFK Rewards",
    )
    titan_reaver_proxy_battles: TitanReaverProxyBattlesSettings = Field(
        default_factory=TitanReaverProxyBattlesSettings,
        alias="Titan Reaver Proxy Battles",
        title="Titan Reaver Proxy Battles",
    )
    supreme_arena: SupremeArenaSettings = Field(
        default_factory=SupremeArenaSettings,
        alias="Supreme Arena",
        title="Supreme Arena",
    )
    custom_routine_one: TaskListSettings = Field(
        default_factory=TaskListSettings,
        alias="Custom Routine 1",
        title="Custom Routine 1",
    )
    custom_routine_two: TaskListSettings = Field(
        default_factory=TaskListSettings,
        alias="Custom Routine 2",
        title="Custom Routine 2",
    )
    custom_routine_three: TaskListSettings = Field(
        default_factory=TaskListSettings,
        alias="Custom Routine 3",
        title="Custom Routine 3",
    )
