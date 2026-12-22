"""AFK Journey Ravaged Realm Mixin."""

import logging
from time import sleep

from adb_auto_player.decorators import register_command, register_custom_routine_choice
from adb_auto_player.exceptions import GameActionFailedError, GameTimeoutError
from adb_auto_player.games.afk_journey.base import AFKJourneyBase
from adb_auto_player.games.afk_journey.battle_state import Mode
from adb_auto_player.games.afk_journey.gui_category import AFKJCategory
from adb_auto_player.models import ConfidenceValue
from adb_auto_player.models.decorators import GUIMetadata
from adb_auto_player.models.geometry import Point
from adb_auto_player.models.image_manipulation import CropRegions
from adb_auto_player.models.template_matching import TemplateMatchResult


class RavagedRealmMixin(AFKJourneyBase):
    """Ravaged Realm Mixin."""

    @register_command(
        name="RavagedRealm",
        gui=GUIMetadata(
            label="Ravaged Realm",
            category=AFKJCategory.EVENTS_AND_OTHER,
            tooltip="Complete the Ravaged Realm event automatically",
        ),
    )
    @register_custom_routine_choice(label="Ravaged Realm")
    def run_ravaged_realm(self) -> None:
        """Complete Ravaged Realm."""
        self.battle_state.mode = Mode.RAVAGED_REALM
        self.start_up()

        try:
            self._enter_ravaged_realm()
            self.sleep_navigation()

            if self._try_skip():
                logging.info("Ravaged Realm skipped successfully.")
            self._run_all_squads()
        except (GameTimeoutError, GameActionFailedError) as e:
            logging.error(str(e))
            return

        logging.info("Ravaged Realm finished.")

    ############################## Helper Functions ##############################

    def _enter_ravaged_realm(self) -> None:
        """Navigate to the Ravaged Realm screen via hamburger menu > Events."""
        logging.info("Entering Ravaged Realm...")
        self.navigate_to_world()
        self._navigate_menu_chain(
            [
                "navigation/hamburger_menu",
                "dailies/hamburger/events",
            ]
        )
        logging.info("Looking for Ravaged Realm label...")
        label = self.wait_for_template(
            "event/ravaged_realm/label.png",
            threshold=ConfidenceValue("75%"),
            timeout_message="Failed to find Ravaged Realm in the events list.",
            timeout=self.min_timeout,
        )
        self.tap(label)
        self.sleep_navigation()
        # Allow initial event entrance animation to finish completely
        sleep(8)

    def _try_skip(self) -> bool:
        """Check for and handle the Skip button if present.

        If the Skip button is visible, tap it and confirm the popup.
        Battle attempts will still run after this.

        Returns:
            True if the skip flow was executed, False otherwise.
        """
        # The main-screen Skip button is orange in recent game versions.
        skip = self.find_any_template(
            templates=[
                "event/ravaged_realm/skip.png",
                "event/ravaged_realm/skip_orange.png",
            ],
            threshold=ConfidenceValue("80%"),
            crop_regions=CropRegions(top=0.7),
        )
        if skip is None:
            return False

        logging.info("Skip button found - tapping and confirming.")
        self.tap(skip)
        self.sleep_action()

        self._tap_till_template_disappears(template="navigation/confirm_text")
        self.sleep_navigation()
        return True

    def _copy_ravaged_realm_formation(self, prep_match: TemplateMatchResult) -> bool:
        """Open Records and copy the first community formation."""
        try:
            if prep_match.template == "battle/records.png":
                records = prep_match
            else:
                records = self.wait_for_template(
                    "battle/records.png",
                    threshold=ConfidenceValue("80%"),
                    timeout_message="Failed to find Records button.",
                    timeout=self.min_timeout,
                )
            self.tap(records)
            self.sleep_navigation()

            # Select the first formation via the Use button.
            use_btn = self.wait_for_template(
                "battle/use.png",
                timeout_message="Failed to find Use button in Records.",
                timeout=self.min_timeout,
            )
            self.tap(use_btn)
            self.sleep_navigation()

            # Press Skip twice to copy the formation to both slots.
            for i in range(2):
                skip_btn = self.wait_for_any_template(
                    templates=["event/ravaged_realm/skip.png"],
                    threshold=ConfidenceValue("80%"),
                    timeout=self.template_timeout,
                    timeout_message=f"Failed to find Skip (press {i + 1}/2).",
                )
                self.tap(skip_btn)
                self.sleep_action()
                self._confirm_skip_battle_popup()
            return True
        except GameTimeoutError as fail:
            logging.error(f"{fail}")
            return False

    def _confirm_skip_battle_popup(self) -> None:
        """Confirm the "Skip this battle using your current formation" popup.

        Newer squads (e.g. Heroic) show this popup after tapping Skip on the prep
        screen. It uses a green check button instead of a "Confirm" text button.
        """
        try:
            check = self.wait_for_template(
                "event/ravaged_realm/skip_battle_confirm.png",
                threshold=ConfidenceValue("80%"),
                crop_regions=CropRegions(top=0.5),
                timeout=3.0,
                timeout_message="No skip battle confirmation popup.",
            )
        except GameTimeoutError:
            return
        logging.info("Confirming skip battle popup...")
        self.tap(check)
        self.sleep_navigation()

    def _click_through_wave_prep_screens(self) -> None:
        """Click Next/Battle buttons through all wave prep screens to start combat."""
        for _ in range(3):
            try:
                btn = self.wait_for_any_template(
                    templates=["battle/next.png", "battle/battle.png"],
                    threshold=ConfidenceValue("80%"),
                    crop_regions=CropRegions(top=0.7),
                    timeout=5.0,
                    timeout_message="No more prep screen buttons.",
                )
                self.tap(btn)
                self.sleep_navigation()
            except GameTimeoutError:
                return

    def _run_battle(self) -> None:
        """Tap Battle to enter prep screen, copy first Records formation, and start."""
        attempts = self.settings.ravaged_realm.attempts
        spend_gold = self.settings.ravaged_realm.spend_gold

        for attempt in range(1, attempts + 1):
            logging.info(
                f"Starting Ravaged Realm battle (Attempt {attempt}/{attempts})..."
            )
            self.sleep_navigation()
            # Tap the Battle button to enter the battle prep screen.
            try:
                battle_btn = self.wait_for_template(
                    "battle/battle.png",
                    threshold=ConfidenceValue("75%"),
                    crop_regions=CropRegions(top=0.6, bottom=0.1),
                    timeout_message="Failed to find Battle button.",
                    timeout=self.min_timeout,
                )
                self.tap(battle_btn)

                # Wait for prep screen interface OR gold purchase popup
                prep_match = self.wait_for_any_template(
                    templates=[
                        "battle/records.png",
                        "battle/formations_icon.png",
                        "battle/spend.png",
                        "battle/gold.png",
                        "navigation/confirm.png",
                        "confirm_text.png",
                    ],
                    threshold=ConfidenceValue("80%"),
                    crop_regions=CropRegions(top=0.4),
                    timeout=max(30.0, self.template_timeout),
                    timeout_message="Failed to load battle prep screen.",
                )

                # If we caught a gold purchase popup instead of the prep screen
                if prep_match.template in [
                    "battle/spend.png",
                    "battle/gold.png",
                    "navigation/confirm.png",
                    "confirm_text.png",
                ]:
                    if not spend_gold:
                        logging.warning("No attempts. Not spending gold. Returning.")
                        self.press_back_button()
                        return
                    logging.info("Confirming gold purchase for battle attempt...")
                    self._click_confirm_on_popup()
                    self.sleep_navigation()

                    # Tap the Battle button again to enter prep screen after purchase
                    logging.info("Tapping Battle button again after purchase...")
                    battle_btn = self.wait_for_template(
                        "battle/battle.png",
                        threshold=ConfidenceValue("75%"),
                        crop_regions=CropRegions(top=0.6, bottom=0.1),
                        timeout_message="Failed to find Battle button after purchase.",
                        timeout=self.min_timeout,
                    )
                    self.tap(battle_btn)
                    self.sleep_navigation()

                    # Now wait for the actual prep screen to load after purchase
                    prep_match = self.wait_for_any_template(
                        templates=[
                            "battle/records.png",
                            "battle/formations_icon.png",
                        ],
                        threshold=ConfidenceValue("80%"),
                        crop_regions=CropRegions(),
                        timeout=max(30.0, self.template_timeout),
                        timeout_message=("Failed to load prep screen after purchase."),
                    )
            except GameTimeoutError as fail:
                logging.error(str(fail))
                return

            if self.settings.ravaged_realm.use_suggested_formations:
                if not self._copy_ravaged_realm_formation(prep_match):
                    return
                self.sleep_navigation()
            else:
                logging.info("Using current formation (skipping Records).")

            logging.info("Initiating battle...")
            self._click_through_wave_prep_screens()
            self.sleep_action()

            logging.info("Waiting for battle to complete or skip button...")
            try:
                templates = [
                    *self._get_battle_over_templates(),
                    "battle/skip.png",
                    "battle/skip_orange.png",
                ]
                match = self.wait_for_any_template(
                    templates=templates,
                    timeout=self.BATTLE_TIMEOUT,
                    crop_regions=CropRegions(),
                    threshold=ConfidenceValue("65%"),
                    delay=1.0,
                    timeout_message="Battle over screen not found after timeout.",
                )

                if match.template in ["battle/skip.png", "battle/skip_orange.png"]:
                    logging.info("Live battle skip button detected. Tapping skip...")
                    self.tap(match)
                    self.sleep_action()

                    match = self.wait_for_any_template(
                        templates=self._get_battle_over_templates(),
                        timeout=max(60.0, self.template_timeout),
                        crop_regions=CropRegions(),
                        threshold=ConfidenceValue("65%"),
                        delay=1.0,
                        timeout_message=(
                            "Battle over screen not found after skipping."
                        ),
                    )
                logging.info("Battle complete. Dismissing result screen...")
                self.sleep_navigation()
                if match.template == "event/ravaged_realm/battle_ended.png":
                    self.tap(self.CENTER_POINT)
                else:
                    self.tap(match)
                self.sleep_navigation()
            except GameTimeoutError as fail:
                logging.error(str(fail))
                break

    def _run_all_squads(self) -> None:
        """Iterate through all squad tabs and run battle attempts."""
        configured_squads = self.settings.ravaged_realm.squads

        # Faction order to maintain consistency
        faction_order = ["Graveborn", "Mauler", "Wilder", "Lightbearer", "Heroic"]

        # Initialize scroll state: None at startup to force alignment
        scroll_state = None
        active_y = 1780

        # Scroll state constants to satisfy lint magic value checks (PLR2004)
        state_left = 1
        state_right = 2

        # Absolute X coordinates for each faction depending on the scroll state.
        # Tab order in game: Graveborn (Immortal), Mauler (Dauntless),
        # Wilder (Sylvan), Lightbearer (Aurora), Heroic.
        # State 1 (scrolled fully to the left):
        #   Graveborn: 310, Mauler: 595, Wilder: 880
        # State 2 (scrolled fully to the right):
        #   Wilder: 355, Lightbearer: 640, Heroic: 923
        state_coords = {
            state_left: {"Graveborn": 310, "Mauler": 595, "Wilder": 880},
            state_right: {"Wilder": 355, "Lightbearer": 640, "Heroic": 923},
        }

        for faction in faction_order:
            if faction not in configured_squads:
                logging.info(f"Squad {faction} disabled in settings. Skipping.")
                continue

            # Pick the scroll state that exposes the target faction. Wilder is
            # visible in both: stay in the current state if possible.
            if faction in ("Graveborn", "Mauler"):
                target_state = state_left
            elif faction == "Wilder" and scroll_state is not None:
                target_state = scroll_state
            else:
                target_state = state_right

            if scroll_state != target_state:
                if target_state == state_left:
                    logging.info("Scrolling squad tab bar to the left (State 1)...")
                    self.swipe_right(y=active_y, sx=200, ex=900, duration=0.5)
                else:
                    logging.info("Scrolling squad tab bar to the right (State 2)...")
                    self.swipe_left(y=active_y, sx=900, ex=200, duration=0.5)
                self.sleep_navigation()
                scroll_state = target_state

            click_x = state_coords[scroll_state][faction]
            logging.info(f"Switching to squad: {faction}...")
            self.tap(Point(click_x, active_y))
            self.sleep_navigation()
            self.sleep_navigation()
            sleep(2)  # Wait for tab expansion transition

            # Check if this squad is unlocked by verifying the presence of
            # the Battle button. (If locked or unavailable, the game shows
            # 'Unavailable' instead of the Battle button)
            battle_match = self.game_find_template_match(
                "battle/battle.png",
                threshold=ConfidenceValue("75%"),
                crop_regions=CropRegions(top=0.6, bottom=0.1),
            )

            if not battle_match:
                logging.info(
                    f"Squad {faction} is locked or battle button not found. Skipping."
                )
                continue

            logging.info(f"Squad {faction} active. Executing battle loop...")
            self._run_battle()
            self.sleep_navigation()
