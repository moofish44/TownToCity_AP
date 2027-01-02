print("[TownToCityAP] Potato runtime initialized!\n")
local processing_request = false

local building_assets = {
    ["DABuilding_PicnicclothTable"] = "/Game/GameData/Buildings/Beautification/DABuilding_PicnicclothTable.DABuilding_PicnicclothTable"
}

local function find_building(building_id)
    local asset_path = building_assets[building_id]

    if asset_path == nil then
        return nil
    end

    local building = StaticFindObject(asset_path)

    if building and building:IsValid() then
        return building
    end

    return nil
end

local function get_active_manager()
    local manager = FindFirstOf("CampaignManager")

    if not manager or not manager:IsValid() then
        return nil
    end

    local active_manager = manager:GET()

    if active_manager and active_manager:IsValid() then
        return active_manager
    end

    return nil
end

local function verify_campaign(campaign_id)
    if not campaign_id or campaign_id == "" then
        return false
    end

    local active_marker_path = os.getenv("LOCALAPPDATA") ..
        "/TownToCity/Saved/SaveGames/" ..
        "TownToCityTempSave/ap_campaign_identity.json"

    local marker_file = io.open(active_marker_path, "r")

    if not marker_file then
        print("[TTC AP] Active campaign passport not found.\n")
        return false
    end

    local marker_contents = marker_file:read("*a")
    marker_file:close()

    local active_campaign_id = marker_contents:match('"campaign_id"%s*:%s*"([^"]+)"')

    if active_campaign_id ~= campaign_id then
        print("[TTC AP] Campaign identity mismatch.\n")
        return false
    end

    return true
end

local function send_response(message, request_id)
    local bridge_path = os.getenv("LOCALAPPDATA") .. "/TownToCityAP/"
    local response_path = bridge_path .. "response_" .. request_id .. ".txt"
    local temp_path = bridge_path .. "response_" .. request_id .. ".tmp"
    local response_file = io.open(temp_path, "w")

    if not response_file then
        print("[TTC AP] Unable to write response.\n")
        return false
    end

    response_file:write(request_id .. "\n" .. message)
    response_file:close()
    local success, err = os.rename(temp_path, response_path)

    if not success then
        print("[TTC AP] Response replacement failed: " .. tostring(err) .. "\n")
        return false
    end

    print("[TTC AP] Response sent: " .. message .. "\n")

    return true
end

local function response_exists(request_id)
    local bridge_path = os.getenv("LOCALAPPDATA") .. "/TownToCityAP/"
    local response_path = bridge_path .. "response_" .. request_id .. ".txt"

    local file = io.open(response_path, "r")

    if file then
        file:close()
        return true
    end

    return false
end

local function apply_building_reward(building_id, campaign_id)
    local manager = get_active_manager()
    local building = find_building(building_id)

    if not manager or not building then
        return "LOOKUP_FAILED"
    end

    if not manager:isCurrentlyInLevel() then
        return "NO_ACTIVE_TOWN"
    end

    if not verify_campaign(campaign_id) then
        return "CAMPAIGN_MISMATCH"
    end

    local state = manager:getBuildingUnlockState(building)

    if state == 3 then
        print("[TTC AP] Reward already unlocked.\n")
        return "ALREADY_UNLOCKED"
    end

    if state ~= 0 then
        return "UNEXPECTED_BUILDING_STATE"
    end

    print("[TTC AP] Applying building reward.\n")

    manager:setBuildingUnlockStateInCampaign(building, 3)

    local new_state = manager:getBuildingUnlockState(building)

    if new_state == 3 then
        print("[TTC AP] Building successfully unlocked!\n")
        return "UNLOCKED"
    end


    return "UNLOCK_FAILED"
end

RegisterKeyBind(Key.F6, function()
    ExecuteInGameThread(function()
        local manager = get_active_manager()
        local building = find_building("DABuilding_PicnicclothTable")

        if not manager or not building then
            print("[TTC AP] Manager or building not found.\n")
            return
        end

        local state = manager:getBuildingUnlockState(building)

        print("[TTC AP] Building unlock state: " .. tostring(state) .. "\n")
    end)
end)

RegisterKeyBind(Key.F7, function()
    if processing_request then
        print("[TTC AP] Delivery already in progress.\n")
        return
    end

    local bridge_path = os.getenv("LOCALAPPDATA") .. "/TownToCityAP/"
    local message_path = bridge_path .. "message.txt"

    local file = io.open(message_path, "r")

    if file then
        local action = file:read("*l")
        local item_id = file:read("*l")
        local building = file:read("*l")
        local campaign_id = file:read("*l")
        local request_id = file:read("*l")
        file:close()

        if not request_id or #request_id ~= 36 or not request_id:match("^[%x%-]+$") then
            print("[TTC AP] Missing request ID.\n")
            return
        end

        if response_exists(request_id) then
            print("[TTC AP] Request already handled.\n")
            return
        end

        if action ~= "GRANT_BUILDING" then
            print("[TTC AP] Invalid action.\n")
            return
        end

        local building_items = {
            [900000] = "DABuilding_PicnicclothTable"
        }

        item_id = tonumber(item_id)

        if item_id == nil then
            print("[TTC AP] Invalid item ID.\n")
            return
        end

        if building_items[item_id] == nil or building_items[item_id] ~= building then
            print("[TTC AP] Invalid building reward.\n")
            return
        end

        if not verify_campaign(campaign_id) then
            return
        end

        print("[TTC AP] Campaign identity verified!\n")

        print("[TTC AP] Action: " .. tostring(action) .. "\n")
        print("[TTC AP] Item ID: " .. tostring(item_id) .. "\n")
        print("[TTC AP] Building: " .. tostring(building) .. "\n")
        print("[TTC AP] Campaign ID: " .. tostring(campaign_id) .. "\n")
        print("[TTC AP] Request ID: " .. request_id .. "\n")

        processing_request = true

        local scheduled, schedule_err = pcall(ExecuteInGameThread, function()
            local success, err = pcall(function()
                if not verify_campaign(campaign_id) then
                    send_response("CAMPAIGN_MISMATCH", request_id)
                    return
                end

                local manager = get_active_manager()

                if not manager or not manager:isCurrentlyInLevel() then
                    print("[TTC AP] No active town loaded.\n")
                    send_response("NO_ACTIVE_TOWN", request_id)
                    return
                end

                print("[TTC AP] Runtime safety checks passed.\n")

                local result = apply_building_reward(building, campaign_id)
                send_response(result, request_id)
            end)

            processing_request = false

            if not success then
                print("[TTC AP] Delivery error: " .. tostring(err) .. "\n")
            end
        end)

        if not scheduled then
            processing_request = false
            print("[TTC AP] Scheduling error: " .. tostring(schedule_err) .. "\n")
        end
    else
        print("[TTC AP] No message found.\n")
    end
end)