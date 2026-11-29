"""Blender version policy shared by setup maintenance and extension registration."""


def blender_support(version):
    major, minor = version[:2]
    if major < 5:
        return "blocked"
    if (major, minor) in {(5, 2), (5, 3)}:
        return "official"
    if (major, minor) in {(5, 0), (5, 1)}:
        return "experimental"
    return "future"


def missing_blender_capabilities(bpy):
    required = {
        "Window": ("workspace", "scene"),
        "WorkSpace": ("sequencer_scene",),
        "Scene": ("sequence_editor_create", "frame_set"),
        "SequenceEditor": ("strips",),
        "StripsTopLevel": ("new_movie",),
        "MovieStrip": ("fps", "elements"),
        "StripElement": ("orig_width", "orig_height"),
    }

    def has_api(name, attribute):
        kind = getattr(bpy.types, name, None)
        rna = getattr(kind, "bl_rna", None)
        if rna is not None and (rna.properties.get(attribute) or rna.functions.get(attribute)):
            return True
        return hasattr(kind, attribute)

    missing = [f"{name}.{attribute}"
               for name, attributes in required.items()
               for attribute in attributes if not has_api(name, attribute)]
    if not any(has_api("MovieStrip", option) for option in ("frame_duration", "frame_final_duration")):
        missing.append("MovieStrip duration")
    return missing


def compatibility_notice(version):
    support = blender_support(version)
    if support == "future":
        return "This Blender version is permitted and has not been officially tested."
    if support == "experimental":
        return "This Blender version has experimental support."
    return ""
